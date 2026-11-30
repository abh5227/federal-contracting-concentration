"""Run the whole pilot from one command:

    python -m src.pipeline --zip "/path/to/FY2025_All_Contracts_Full_20260906.zip"

Steps
  1. inventory + register the zip in data/manifest.csv (via src.download.register)
  2. Layer A: each CSV member -> data/scratch -> Parquet (all text) -> scratch deleted
  3. Layer B: typed working table built from Layer A
  4. independent audit of the raw CSVs (Python csv + Decimal, streamed from the zip)
  5. reconciliation checks -> reports/reconciliation_fy<YYYY>.md / .json
  6. manifest row updated with the row count and obligation total

The zip is only ever read. Optional: --api-check calls the USAspending API for
check 14 (network); without it, a cached response is used if one exists.
"""

from __future__ import annotations

import argparse
import csv
import platform
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pyarrow

from . import api_check, audit, config, convert, download, inventory, manifest, reconcile


class CheckpointStop(SystemExit):
    """Raised when the brief says to stop and ask instead of continuing."""


def log(msg: str) -> None:
    print(msg, flush=True)


def preflight_disk(zip_path: Path) -> dict:
    free = shutil.disk_usage(config.DATA_DIR if config.DATA_DIR.exists() else config.REPO_ROOT).free
    import zipfile
    with zipfile.ZipFile(zip_path) as zf:
        largest = max(i.file_size for i in zf.infolist())
    # One extracted member + Parquet output (~ size of the compressed zip, generously x2) + DuckDB spill room.
    needed = largest + 2 * zip_path.stat().st_size + 4 * 1024**3
    return {"free_bytes": free, "largest_member_bytes": largest, "estimated_need_bytes": needed,
            "tight": free < 2 * needed}


def step1_inventory(zip_path: Path) -> tuple[dict, dict]:
    reg = download.register(zip_path)
    inv, row = reg["inventory"], reg["row"]
    name = inv["name"]
    problems = []
    if not name["matched"]:
        problems.append(f"zip name {zip_path.name!r} does not match FY####_<scope>_Contracts_Full_YYYYMMDD.zip")
    else:
        if name["kind"] != "Contracts" or name["type"] != "Full":
            problems.append(f"zip is a {name['kind']} {name['type']} file, not Contracts Full")
        member_fys = {m.name_parts.get("fy") for m in inv["csv_members"]}
        if member_fys != {str(name["fiscal_year"])}:
            problems.append(f"member file names carry fiscal year(s) {member_fys}, zip says {name['fiscal_year']}")
    if not inv["csv_members"]:
        problems.append("zip contains no CSV members")
    if not inv["headers_identical"]:
        problems.append(f"CSV members have different headers: {inv['header_mismatches']}")
    if inv["duplicate_column_names"]:
        problems.append(f"duplicate column names: {inv['duplicate_column_names']}")
    cols = inventory.check_expected_columns(inv["columns"])
    if len(cols["brief_missing"]) > config.MAX_MISSING_BRIEF_COLUMNS:
        problems.append(f"{len(cols['brief_missing'])} expected columns missing: {cols['brief_missing']}")
    if cols["lineage_name_collisions"]:
        problems.append(f"source already has lineage column names {cols['lineage_name_collisions']}")
    if problems:
        raise CheckpointStop("CHECKPOINT - stopping so a person can decide:\n  - " + "\n  - ".join(problems))
    return inv, {"manifest_row": row, "column_check": cols}


def write_columns_file(inv: dict, fy: int) -> Path:
    out = config.REPORTS_DIR / f"columns_fy{fy}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"# {len(inv['columns'])} columns, identical in all {len(inv['csv_members'])} CSV members "
             f"of {Path(inv['zip_path']).name}: {inv['headers_identical']}"]
    lines += [f"{i}\t{c}" for i, c in enumerate(inv["columns"], start=1)]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def write_column_report(layer_b: dict, fy: int) -> Path:
    out = config.REPORTS_DIR / f"layer_b_columns_fy{fy}.csv"
    rows = layer_b["column_report"]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--zip", required=True, type=Path, help="path to the USAspending archive zip (read-only)")
    p.add_argument("--api-check", action="store_true", help="call the USAspending API for check 14 (network)")
    p.add_argument("--seed", type=int, default=config.SPOT_CHECK_SEED, help="spot-check seed")
    p.add_argument("--skip-layer-a", action="store_true",
                   help="development only: reuse existing Layer A files instead of re-converting")
    args = p.parse_args(argv)

    started = time.time()
    zip_path = args.zip.expanduser().resolve()
    run = {"started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "zip": str(zip_path),
           "python": sys.version.split()[0], "platform": platform.platform(),
           "duckdb": duckdb.__version__, "pyarrow": pyarrow.__version__, "argv": sys.argv, "timings_s": {}}

    def timed(name, fn, *a, **kw):
        t0 = time.time()
        out = fn(*a, **kw)
        run["timings_s"][name] = round(time.time() - t0, 1)
        return out

    log(f"Source zip: {zip_path}")
    disk = preflight_disk(zip_path)
    log(f"Disk: {disk['free_bytes']/1024**3:.0f} GiB free, ~{disk['estimated_need_bytes']/1024**3:.0f} GiB needed"
        + ("  ** TIGHT **" if disk["tight"] else ""))
    run["disk"] = disk

    log("Step 1: inventory and register")
    inv, step1 = timed("inventory_and_register", step1_inventory, zip_path)
    fy = inv["name"]["fiscal_year"]
    log(f"  FY{fy}, {len(inv['csv_members'])} CSV members, {len(inv['columns'])} columns, "
        f"headers identical: {inv['headers_identical']}; brief columns missing: {step1['column_check']['brief_missing']}")
    log(f"  columns -> {write_columns_file(inv, fy)}")

    log("Step 2: Layer A (lossless text Parquet, one file per member)")
    if args.skip_layer_a:
        layer_a = []
        for m in inv["csv_members"]:
            path = config.layer_a_dir(fy) / (Path(m.name).stem + ".parquet")
            if not path.exists():
                raise FileNotFoundError(f"--skip-layer-a given but {path} is missing")
            layer_a.append({"member": m.name, "parquet": str(path), "parquet_bytes": path.stat().st_size,
                            "reused": True})
        log("  reusing existing Layer A files (--skip-layer-a)")
    else:
        layer_a = timed("layer_a", convert.build_layer_a, zip_path, inv["csv_members"], inv["columns"], fy, log=log)
    stray = sorted({p.name for p in config.layer_a_dir(fy).glob("*.parquet")} - {Path(r["parquet"]).name for r in layer_a})
    if stray:
        log(f"  note: ignoring unexpected files in Layer A folder: {stray}")

    log("Step 3: Layer B (typed working table)")
    layer_b = timed("layer_b", convert.build_layer_b, [Path(r["parquet"]) for r in layer_a], inv["columns"], fy, log=log)
    log(f"  column report -> {write_column_report(layer_b, fy)}")

    log("Step 4: independent raw-CSV audit (Python csv + Decimal, streamed from the zip)")
    raw = timed("audit", audit.audit_zip, zip_path, inv["csv_members"], inv["columns"], seed=args.seed, log=log)
    log(f"  audit saved -> {audit.save_audit(raw, fy)}")

    api = None
    if args.api_check:
        log("Step 4b: USAspending API (network)")
        try:
            api = timed("api", api_check.fetch, fy, log=log)
        except Exception as e:  # noqa: BLE001 - the check is optional; record and move on
            log(f"  API check skipped after {api_check.MAX_ATTEMPTS} attempts: {e}")
    else:
        api = api_check.load_cached(fy)
        if api:
            log(f"  using cached API response from {api['retrieved_at_utc']}")

    log("Step 5: reconciliation")
    result = timed("reconciliation", reconcile.run_all, inv, layer_a, layer_b, raw, fy, api, log=log)
    md = config.REPORTS_DIR / f"reconciliation_fy{fy}.md"
    js = md.with_suffix(".json")
    reconcile.write_markdown(result, md)
    reconcile.write_json(result, js)
    log(f"  reports -> {md}, {js}")

    log("Step 6: manifest totals")
    manifest.upsert_row({"file_name": zip_path.name, "sha256": step1["manifest_row"]["sha256"],
                         "row_count": str(raw["total"]["records"]),
                         "obligation_total": str(raw["total"]["obligation_sum"])})

    run["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    run["total_seconds"] = round(time.time() - started, 1)
    run["status_counts"] = result["status_counts"]
    (config.REPORTS_DIR / f"run_log_fy{fy}.txt").write_text(
        "\n".join(f"{k}: {v}" for k, v in run.items()) + "\n", encoding="utf-8")

    log("")
    log(f"Rows: {result['row_count']:,}   Grand total obligations: {reconcile.money(result['grand_total_obligations'])}")
    for c in result["checks"]:
        log(f"  {c['id']:>2}. {c['status']:<4} {c['title']}")
    log(f"Done in {run['total_seconds']:.0f}s.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
