"""Step 4: reconciliation checks and the two report files.

Each check returns a dict with an id, a status (PASS / WARN / FAIL, or SKIP
for the optional API check when it was not run), the criterion used, the
actual numbers, and one sentence on what the result means.

Status rules are written in each check's `criterion` and were fixed before
the data was examined. Descriptive checks (7, 8, 9) PASS when their parts add
back exactly to the grand total; they exist to show the numbers, not to judge
them.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path

from . import config
from .convert import connect, parquet_list_sql, q

ZERO = Decimal(0)


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def money(x) -> str:
    if x is None:
        return "n/a"
    x = Decimal(x)
    return f"-${-x:,.2f}" if x < 0 else f"${x:,.2f}"


def billions(x) -> str:
    if x is None:
        return "n/a"
    b = Decimal(x) / Decimal(1_000_000_000)
    return f"-${-b:,.2f}B" if b < 0 else f"${b:,.2f}B"


def pct(num, den, places: int = 2) -> str:
    if not den:
        return "n/a"
    return f"{Decimal(num) * 100 / Decimal(den):.{places}f}%"


def share(num, den) -> Decimal | None:
    return None if not den else Decimal(num) / Decimal(den)


def check(cid, section, title, status, criterion, meaning, numbers, details=None) -> dict:
    return {"id": cid, "section": section, "title": title, "status": status, "criterion": criterion,
            "meaning": meaning, "numbers": numbers, "details": details or {}}


def rows(con, sql, params=None) -> list[tuple]:
    return con.execute(sql, params or []).fetchall()


def one(con, sql, params=None):
    return con.execute(sql, params or []).fetchone()


# ---------------------------------------------------------------------------
# A. Nothing lost in conversion
# ---------------------------------------------------------------------------

def check_1_row_counts(con, audit, layer_a_files) -> dict:
    a_counts = {r[0]: r[1] for r in rows(con, "SELECT _source_file, COUNT(*) FROM a GROUP BY 1")}
    b_counts = {r[0]: r[1] for r in rows(con, "SELECT _source_file, COUNT(*) FROM b GROUP BY 1")}
    # _source_row must run 1..n with no gaps or repeats in each member.
    numbering = {r[0]: {"min": r[1], "max": r[2], "distinct": r[3]} for r in rows(
        con, "SELECT _source_file, MIN(_source_row), MAX(_source_row), COUNT(DISTINCT _source_row) FROM a GROUP BY 1")}
    per_member, ok = [], True
    for m in audit["members"]:
        name = m["member"]
        raw, la, lb = m["records"], a_counts.get(name, 0), b_counts.get(name, 0)
        nb = numbering.get(name, {})
        contiguous = nb.get("min") == 1 and nb.get("max") == la and nb.get("distinct") == la
        match = raw == la == lb and contiguous
        ok &= match
        per_member.append({"member": name, "raw_csv_records": raw, "layer_a_rows": la, "layer_b_rows": lb,
                           "layer_a_row_numbers_contiguous": contiguous, "match": match})
    raw_t = audit["total"]["records"]
    la_t, lb_t = sum(a_counts.values()), sum(b_counts.values())
    anomalies = audit["total"]["wrong_field_count"] + audit["total"]["csv_errors"]
    ok &= raw_t == la_t == lb_t and anomalies == 0 and set(a_counts) == {m["member"] for m in audit["members"]}
    status = "PASS" if ok else "FAIL"
    meaning = ("Every CSV record became exactly one Layer A row and one Layer B row; nothing was lost or added."
               if ok else "Row counts differ between the raw CSV and the Parquet layers; see per-member table.")
    return check(1, "A", "Row counts match", status,
                 "PASS if, for every member and in total, the raw CSV record count (Python csv module, streamed "
                 "from the zip) equals the Layer A and Layer B row counts, Layer A row numbers run 1..n with no "
                 "gaps, and the raw parser found no malformed records.",
                 meaning,
                 {"raw_csv_records": raw_t, "layer_a_rows": la_t, "layer_b_rows": lb_t,
                  "malformed_records": audit["total"]["wrong_field_count"], "csv_parse_errors": audit["total"]["csv_errors"]},
                 {"per_member": per_member, "independent_method": audit["method"]})


def check_2_dollar_totals(con, audit) -> dict:
    col = q(config.OBLIGATION_COL)
    a_rows = rows(con, f"""
        SELECT _source_file,
               SUM(TRY_CAST(NULLIF({col}, '') AS DECIMAL(38,6))),
               COUNT(*) FILTER (WHERE {col} <> '' AND TRY_CAST({col} AS DECIMAL(38,6)) IS NULL)
        FROM a GROUP BY 1""")
    a_sum = {r[0]: r[1] or ZERO for r in a_rows}
    a_fail = sum(r[2] for r in a_rows)
    b_sum = {r[0]: r[1] or ZERO for r in rows(con, f"SELECT _source_file, SUM({col}) FROM b GROUP BY 1")}
    per_member, ok = [], True
    for m in audit["members"]:
        name = m["member"]
        raw = Decimal(m["obligation_sum"])
        match = raw == a_sum.get(name) == b_sum.get(name)
        ok &= match
        per_member.append({"member": name, "raw_csv_decimal_sum": raw, "layer_a_sum": a_sum.get(name),
                           "layer_b_sum": b_sum.get(name), "match": match})
    t = audit["total"]
    raw_t = Decimal(t["obligation_sum"])
    la_t = sum(a_sum.values(), ZERO)
    lb_t = sum(b_sum.values(), ZERO)
    ok &= raw_t == la_t == lb_t and t["obligation_unparseable"] == 0 and a_fail == 0
    return check(2, "A", "Dollar totals match", "PASS" if ok else "FAIL",
                 "PASS if the sum of federal_action_obligation is exactly equal (no rounding) across the raw CSV "
                 "(Python Decimal), Layer A (DuckDB DECIMAL(38,6) over the text) and Layer B (DECIMAL(18,2)), "
                 "per member and in total, and no value failed to parse.",
                 (f"All three sums agree to the cent at {money(raw_t)}." if ok else
                  "The obligation totals disagree between layers; see per-member table."),
                 {"raw_csv_decimal_sum": raw_t, "layer_a_sum": la_t, "layer_b_sum": lb_t,
                  "difference_raw_minus_b": raw_t - lb_t,
                  "blank_values": t["obligation_blank"], "unparseable_values_raw": t["obligation_unparseable"],
                  "unparseable_values_layer_a": a_fail, "non_canonical_format_values": t["obligation_noncanonical"],
                  "max_decimal_places_seen": t["obligation_max_decimal_places"]},
                 {"per_member": per_member})


def _layer_b_matches(kind: str, raw: str, typed) -> bool:
    if raw == "":
        return typed is None
    if typed is None:
        return False
    if kind == "text":
        return typed == raw
    if kind == "decimal":
        return Decimal(raw) == typed
    if kind == "date":
        return typed.isoformat() == raw
    if kind == "int":
        return int(raw) == typed
    raise ValueError(kind)


def check_3_spot_check(con, audit, header) -> dict:
    a_cols = ", ".join(q(c) for c in header)
    b_spec = [c for c in config.LAYER_B_COLUMNS if c["name"] in header]
    b_cols = ", ".join(q(c["name"]) for c in b_spec)
    key_idx = header.index("contract_transaction_unique_key")
    sampled, a_mismatches, b_mismatches, missing = [], [], [], []
    fields_compared = 0
    for s in audit["sample"]:
        got_a = rows(con, f"SELECT {a_cols} FROM a WHERE _source_file = ? AND _source_row = ?", [s["member"], s["row"]])
        got_b = rows(con, f"SELECT {b_cols} FROM b WHERE _source_file = ? AND _source_row = ?", [s["member"], s["row"]])
        sampled.append({"member": s["member"], "row": s["row"], "contract_transaction_unique_key": s["values"][key_idx]})
        if len(got_a) != 1 or len(got_b) != 1:
            missing.append({"member": s["member"], "row": s["row"], "layer_a_hits": len(got_a), "layer_b_hits": len(got_b)})
            continue
        for col, raw, val in zip(header, s["values"], got_a[0]):
            fields_compared += 1
            if raw != val:
                a_mismatches.append({"member": s["member"], "row": s["row"], "column": col,
                                     "csv": raw[:200], "layer_a": None if val is None else val[:200]})
        for spec, typed in zip(b_spec, got_b[0]):
            raw = s["values"][header.index(spec["name"])]
            if not _layer_b_matches(spec["kind"], raw, typed):
                b_mismatches.append({"member": s["member"], "row": s["row"], "column": spec["name"],
                                     "csv": raw[:200], "layer_b": str(typed)[:200]})
    ok = not (a_mismatches or b_mismatches or missing) and len(sampled) == audit["sample_size"]
    return check(3, "A", "Spot check: 20 random rows field by field", "PASS" if ok else "FAIL",
                 f"PASS if each of the {audit['sample_size']} sampled CSV records (reservoir sample, seed "
                 f"{audit['seed']}) is found exactly once in Layer A by (_source_file, _source_row) and all "
                 f"{len(header)} fields are byte-for-byte equal as strings; and the Layer B row holds the same value "
                 "after its documented cast ('' -> NULL, decimal/date/int parsed).",
                 ("All sampled rows match the CSV exactly in Layer A, and their typed values in Layer B agree."
                  if ok else "Some sampled fields differ between the CSV and the Parquet layers; see details."),
                 {"seed": audit["seed"], "rows_sampled": len(sampled), "layer_a_fields_compared": fields_compared,
                  "layer_a_mismatched_fields": len(a_mismatches), "layer_b_mismatched_fields": len(b_mismatches),
                  "rows_not_found": len(missing)},
                 {"sampled_rows": sampled, "layer_a_mismatches": a_mismatches[:50],
                  "layer_b_mismatches": b_mismatches[:50], "rows_not_found": missing})


# ---------------------------------------------------------------------------
# B. The file is what we think it is
# ---------------------------------------------------------------------------

def check_4_dates(con, fy: int) -> dict:
    start, end = date(fy - 1, 10, 1), date(fy, 9, 30)
    r = one(con, f"""
        SELECT COUNT(*),
               COUNT(*) FILTER (WHERE action_date IS NULL),
               COUNT(*) FILTER (WHERE action_date < DATE '{start}'),
               COUNT(*) FILTER (WHERE action_date > DATE '{end}'),
               COUNT(*) FILTER (WHERE action_date_fiscal_year IS NULL),
               COUNT(*) FILTER (WHERE action_date_fiscal_year <> {fy}),
               COUNT(*) FILTER (WHERE action_date IS NOT NULL AND action_date_fiscal_year IS NOT NULL AND
                   action_date_fiscal_year <> (year(action_date) + CASE WHEN month(action_date) >= 10 THEN 1 ELSE 0 END)),
               MIN(action_date), MAX(action_date)
        FROM b""")
    total, null_d, before, after, null_fy, wrong_fy, inconsistent, dmin, dmax = r
    examples = rows(con, f"""
        SELECT contract_transaction_unique_key, action_date, action_date_fiscal_year, _source_file, _source_row
        FROM b WHERE action_date IS NULL OR action_date < DATE '{start}' OR action_date > DATE '{end}'
              OR action_date_fiscal_year IS NULL OR action_date_fiscal_year <> {fy}
        LIMIT {config.EXAMPLES_PER_CHECK}""")
    out_of_range = before + after + wrong_fy + inconsistent
    status = "FAIL" if out_of_range else ("WARN" if null_d or null_fy else "PASS")
    meaning = (f"Every row is an FY{fy} action ({dmin} to {dmax}); the file is the fiscal year it claims to be."
               if status == "PASS" else
               "Some rows fall outside FY{fy} or lack a usable date; the file is not purely FY{fy}.".format(fy=fy))
    return check(4, "B", f"Dates are in FY{fy}", status,
                 f"PASS if every action_date is within {start}..{end}, action_date_fiscal_year = {fy} on every row, "
                 "and the two agree; WARN if the only problems are missing/unparseable values; FAIL if any row is "
                 "out of range or inconsistent.",
                 meaning,
                 {"rows": total, "action_date_missing_or_unparseable": null_d, "before_start": before,
                  "after_end": after, "fiscal_year_missing": null_fy, f"fiscal_year_not_{fy}": wrong_fy,
                  "fiscal_year_inconsistent_with_date": inconsistent, "min_action_date": dmin, "max_action_date": dmax},
                 {"examples": [dict(zip(["key", "action_date", "fiscal_year", "file", "row"], e)) for e in examples]})


def check_5_unique_keys(con) -> dict:
    total, distinct, nulls = one(con, """
        SELECT COUNT(*), COUNT(DISTINCT contract_transaction_unique_key),
               COUNT(*) FILTER (WHERE contract_transaction_unique_key IS NULL) FROM b""")
    dup_keys, dup_rows, dup_dollars = one(con, """
        SELECT COUNT(*), COALESCE(SUM(n), 0), COALESCE(SUM(dollars), 0) FROM (
            SELECT contract_transaction_unique_key, COUNT(*) n, SUM(federal_action_obligation) dollars
            FROM b WHERE contract_transaction_unique_key IS NOT NULL GROUP BY 1 HAVING COUNT(*) > 1)""")
    examples = rows(con, f"""
        SELECT contract_transaction_unique_key, COUNT(*) n, SUM(federal_action_obligation),
               list(_source_file || ':' || CAST(_source_row AS VARCHAR) ORDER BY _source_member_idx, _source_row)
        FROM b WHERE contract_transaction_unique_key IS NOT NULL
        GROUP BY 1 HAVING COUNT(*) > 1 ORDER BY n DESC, 1 LIMIT {config.EXAMPLES_PER_CHECK}""")
    ok = dup_keys == 0 and nulls == 0
    return check(5, "B", "Transaction keys are unique", "PASS" if ok else "FAIL",
                 "PASS if contract_transaction_unique_key is non-blank and appears exactly once on every row. "
                 "Duplicates are reported, never removed.",
                 ("Each row is a distinct transaction, so summing rows does not double count."
                  if ok else "Some transaction keys repeat (or are blank); summing rows may double count them."),
                 {"rows": total, "distinct_keys": distinct, "blank_keys": nulls, "keys_appearing_more_than_once": dup_keys,
                  "rows_on_duplicated_keys": dup_rows, "dollars_on_duplicated_keys": dup_dollars},
                 {"examples": [dict(zip(["key", "rows", "dollars", "locations"], e)) for e in examples]})


def check_6_missing(con, header) -> dict:
    cols = [c for c in config.LAYER_B_COLUMNS if c["name"] in header]
    parts = ["COUNT(*)", "SUM(federal_action_obligation)", "SUM(abs(federal_action_obligation))"]
    for c in cols:
        n = q(c["name"])
        parts += [f"COUNT(*) FILTER (WHERE {n} IS NULL)",
                  f"SUM(federal_action_obligation) FILTER (WHERE {n} IS NULL)",
                  f"SUM(abs(federal_action_obligation)) FILTER (WHERE {n} IS NULL)"]
    r = one(con, f"SELECT {', '.join(parts)} FROM b")
    total, net, gross = r[0], r[1], r[2]
    table, flagged = [], []
    for i, c in enumerate(cols):
        n_null, d_net, d_gross = r[3 + 3 * i], r[4 + 3 * i] or ZERO, r[5 + 3 * i] or ZERO
        row_share, gross_share = share(n_null, total), share(d_gross, gross)
        is_flag = (row_share or 0) >= config.MISSING_WARN_SHARE or (gross_share or 0) >= config.MISSING_WARN_SHARE
        entry = {"column": c["name"], "focus": c["name"] in config.MISSINGNESS_FOCUS, "kind": c["kind"],
                 "blank_or_null_rows": n_null, "row_share": row_share, "net_dollars_on_those_rows": d_net,
                 "net_dollar_share": share(d_net, net), "gross_dollars_on_those_rows": d_gross,
                 "gross_dollar_share": gross_share, "at_or_above_1pct": is_flag}
        table.append(entry)
        if is_flag and entry["focus"]:
            flagged.append(c["name"])
    status = "WARN" if flagged else "PASS"
    return check(6, "B", "Missing values", status,
                 f"For each Layer B column, NULL counts blank text and failed casts. WARN if any focus column "
                 f"({', '.join(config.MISSINGNESS_FOCUS)}) is blank on at least {config.MISSING_WARN_SHARE:.0%} of "
                 "rows or of gross (absolute) dollars; otherwise PASS. Never FAIL: missingness describes the data.",
                 (f"Focus columns with notable gaps: {', '.join(flagged)}." if flagged else
                  "All focus columns are filled on more than 99% of rows and dollars."),
                 {"rows": total, "net_dollars": net, "gross_dollars": gross, "focus_columns_flagged": flagged},
                 {"columns": table})


# ---------------------------------------------------------------------------
# C. Dollars behave sensibly
# ---------------------------------------------------------------------------

def check_7_negative_zero(con) -> dict:
    r = one(con, """
        SELECT COUNT(*), SUM(federal_action_obligation),
               COUNT(*) FILTER (WHERE federal_action_obligation < 0), SUM(federal_action_obligation) FILTER (WHERE federal_action_obligation < 0),
               COUNT(*) FILTER (WHERE federal_action_obligation = 0),
               COUNT(*) FILTER (WHERE federal_action_obligation > 0), SUM(federal_action_obligation) FILTER (WHERE federal_action_obligation > 0),
               COUNT(*) FILTER (WHERE federal_action_obligation IS NULL),
               MIN(federal_action_obligation), MAX(federal_action_obligation)
        FROM b""")
    total, net, n_neg, s_neg, n_zero, n_pos, s_pos, n_null, vmin, vmax = r
    s_neg, s_pos = s_neg or ZERO, s_pos or ZERO
    ties = (n_neg + n_zero + n_pos + n_null == total) and (s_neg + s_pos == net)
    return check(7, "C", "Negative and zero amounts", "PASS" if ties else "FAIL",
                 "Descriptive. PASS if negative + zero + positive + blank rows add back to all rows and negative + "
                 "positive dollars add back to the net total exactly. All rows are kept.",
                 (f"{n_neg:,} deobligations ({pct(n_neg, total)} of rows) remove {money(-s_neg)}; "
                  f"{n_zero:,} rows ({pct(n_zero, total)}) are zero-dollar actions. All are kept."),
                 {"rows": total, "negative_rows": n_neg, "negative_sum": s_neg, "zero_rows": n_zero,
                  "positive_rows": n_pos, "positive_sum": s_pos, "blank_rows": n_null, "net_total": net,
                  "largest_single_deobligation": vmin, "largest_single_obligation": vmax})


def check_8_by_agency(con) -> dict:
    net = one(con, "SELECT SUM(federal_action_obligation) FROM b")[0]
    agencies = rows(con, """
        SELECT awarding_agency_code, awarding_agency_name, COUNT(*), SUM(federal_action_obligation)
        FROM b GROUP BY 1, 2 ORDER BY 4 DESC NULLS LAST, 1""")
    table = [{"awarding_agency_code": c, "awarding_agency_name": n, "rows": k, "obligations": s or ZERO,
              "share_of_total": share(s or ZERO, net)} for c, n, k, s in agencies]
    multi_name = rows(con, """
        SELECT awarding_agency_code, list(DISTINCT awarding_agency_name) FROM b
        GROUP BY 1 HAVING COUNT(DISTINCT awarding_agency_name) > 1""")
    blank = [t for t in table if t["awarding_agency_code"] is None]
    ties = sum((t["obligations"] for t in table), ZERO) == net
    status = "FAIL" if not ties else ("WARN" if blank or multi_name else "PASS")
    return check(8, "C", "Totals by awarding agency", status,
                 "Descriptive. PASS if agency totals add back exactly to the grand total, every row has an "
                 "awarding agency code, and each code has a single name; WARN if blanks or multiple names exist.",
                 (f"{len(table)} awarding agencies; the largest, {table[0]['awarding_agency_name']}, holds "
                  f"{pct(table[0]['obligations'], net)} of net obligations." if table else "No agencies found."),
                 {"agencies": len(table), "net_total": net, "rows_without_agency_code": sum(t["rows"] for t in blank),
                  "codes_with_multiple_names": len(multi_name)},
                 {"agencies": table, "codes_with_multiple_names": [dict(code=c, names=n) for c, n in multi_name]})


def _shape(value: str | None) -> str:
    if value is None:
        return "(blank)"
    return re.sub(r"[A-Za-z]", "A", re.sub(r"[0-9]", "9", value))


def check_9_modifications(con) -> dict:
    total, net = one(con, "SELECT COUNT(*), SUM(federal_action_obligation) FROM b")
    values = rows(con, """
        SELECT modification_number, COUNT(*), SUM(federal_action_obligation) FROM b
        GROUP BY 1 ORDER BY 2 DESC, 1""")
    top = [{"modification_number": v, "rows": k, "row_share": share(k, total), "obligations": s or ZERO,
            "dollar_share": share(s or ZERO, net)} for v, k, s in values[:30]]
    shapes: dict[str, list] = {}
    for v, k, s in values:
        sh = shapes.setdefault(_shape(v), [0, ZERO, 0])
        sh[0] += k
        sh[1] += s or ZERO
        sh[2] += 1
    shape_table = sorted(({"shape": k, "rows": a, "obligations": b, "distinct_values": n}
                          for k, (a, b, n) in shapes.items()), key=lambda d: -d["rows"])
    ties = sum(k for _, k, _ in values) == total and sum((s or ZERO for _, _, s in values), ZERO) == net
    zero_row = next((t for t in top if t["modification_number"] == "0"), None)
    meaning = (f"{len(values):,} distinct modification numbers. '0' covers "
               f"{pct(zero_row['rows'], total) if zero_row else '0%'} of rows and "
               f"{pct(zero_row['obligations'], net) if zero_row else '0%'} of dollars; the rest are mostly "
               "agency-specific modification codes (see shapes).")
    return check(9, "C", "Original awards vs. modifications", "PASS" if ties else "FAIL",
                 "Descriptive. PASS if rows and dollars by modification_number add back exactly to the totals. "
                 "Shows the actual coding instead of assuming the original award is '0'.",
                 meaning,
                 {"distinct_values": len(values), "rows": total, "net_total": net,
                  "rows_with_mod_0": zero_row["rows"] if zero_row else 0,
                  "dollars_with_mod_0": zero_row["obligations"] if zero_row else ZERO},
                 {"top_values": top, "shapes": shape_table[:25],
                  "shape_legend": "digits shown as 9, letters as A"})


# ---------------------------------------------------------------------------
# D. Collapsing transactions to one figure per award
# ---------------------------------------------------------------------------

KEY_A = "contract_award_unique_key"
KEY_B = ("award_id_piid", "awarding_sub_agency_code", "parent_award_id_piid")


def check_10_award_keys(con) -> dict:
    kb = ", ".join(KEY_B)
    n_a = one(con, f"SELECT COUNT(*) FROM (SELECT {KEY_A} FROM b GROUP BY 1)")[0]
    n_b = one(con, f"SELECT COUNT(*) FROM (SELECT {kb} FROM b GROUP BY ALL)")[0]
    a_null = one(con, f"SELECT COUNT(*) FROM b WHERE {KEY_A} IS NULL")[0]
    b_null = one(con, f"SELECT COUNT(*) FROM b WHERE award_id_piid IS NULL OR awarding_sub_agency_code IS NULL")[0]
    # (a) keys that span more than one (b) group, and the reverse.
    con.execute(f"CREATE OR REPLACE TEMP TABLE pairs AS SELECT DISTINCT {KEY_A}, {kb} FROM b")
    a_split = one(con, f"SELECT COUNT(*) FROM (SELECT {KEY_A} FROM pairs GROUP BY 1 HAVING COUNT(*) > 1)")[0]
    b_split = one(con, f"SELECT COUNT(*) FROM (SELECT {kb} FROM pairs GROUP BY ALL HAVING COUNT(*) > 1)")[0]
    # NULL-safe joins: a plain JOIN/USING never matches NULL keys, and definitive
    # contracts have a blank parent PIID.
    on_b = " AND ".join(f"b.{k} IS NOT DISTINCT FROM s.{k}" for k in KEY_B)
    b_split_rows, b_split_dollars = one(con, f"""
        SELECT COUNT(*), COALESCE(SUM(b.federal_action_obligation), 0) FROM b
        JOIN (SELECT {kb} FROM pairs GROUP BY ALL HAVING COUNT(*) > 1) s ON {on_b}""")
    a_split_rows, a_split_dollars = one(con, f"""
        SELECT COUNT(*), COALESCE(SUM(b.federal_action_obligation), 0) FROM b
        JOIN (SELECT {KEY_A} FROM pairs GROUP BY 1 HAVING COUNT(*) > 1) s
          ON b.{KEY_A} IS NOT DISTINCT FROM s.{KEY_A}""")
    ex_b = rows(con, f"""
        SELECT {kb}, list({KEY_A} ORDER BY {KEY_A}) FROM pairs GROUP BY ALL HAVING COUNT(*) > 1
        ORDER BY 1, 2, 3 LIMIT {config.EXAMPLES_PER_CHECK}""")
    ex_a = rows(con, f"""
        SELECT {KEY_A}, list(struct_pack({kb})) FROM pairs GROUP BY 1 HAVING COUNT(*) > 1
        ORDER BY 1 LIMIT {config.EXAMPLES_PER_CHECK}""")
    agree = a_split == 0 and b_split == 0 and n_a == n_b
    return check(10, "D", "Two ways to define one contract", "PASS" if agree else "WARN",
                 "PASS if grouping by (a) contract_award_unique_key and by (b) award_id_piid + "
                 "awarding_sub_agency_code + parent_award_id_piid give the identical partition of rows (one-to-one). "
                 "WARN if they differ: this is a definitional choice for the team, not a pipeline error. Note: SQL "
                 "GROUP BY treats blank (NULL) parent PIIDs as one value, which is what we want for definitive contracts.",
                 (f"Both definitions give the same {n_a:,} awards." if agree else
                  f"(a) gives {n_a:,} awards and (b) gives {n_b:,}; {b_split:,} (b)-groups contain more than one (a) key "
                  f"({b_split_rows:,} rows, {money(b_split_dollars)}), and {a_split:,} (a) keys span more than one (b)-group."),
                 {"awards_by_a": n_a, "awards_by_b": n_b, "rows_with_blank_a_key": a_null,
                  "rows_with_blank_b_parts": b_null,
                  "b_groups_containing_multiple_a_keys": b_split, "rows_in_those_b_groups": b_split_rows,
                  "dollars_in_those_b_groups": b_split_dollars,
                  "a_keys_spanning_multiple_b_groups": a_split, "rows_in_those_a_keys": a_split_rows,
                  "dollars_in_those_a_keys": a_split_dollars},
                 {"examples_b_group_with_several_a_keys": [
                     {"award_id_piid": e[0], "awarding_sub_agency_code": e[1], "parent_award_id_piid": e[2],
                      "contract_award_unique_keys": e[3]} for e in ex_b],
                  "examples_a_key_with_several_b_groups": [{"contract_award_unique_key": e[0], "b_groups": e[1]} for e in ex_a]})


def _award_nets(keys: str) -> str:
    return f"SELECT {keys}, SUM(federal_action_obligation) AS net, COUNT(*) AS n FROM b GROUP BY ALL"


def check_11_conservation(con) -> dict:
    total = one(con, "SELECT SUM(federal_action_obligation) FROM b")[0]
    sum_a = one(con, f"SELECT SUM(net) FROM ({_award_nets(KEY_A)})")[0]
    sum_b = one(con, f"SELECT SUM(net) FROM ({_award_nets(', '.join(KEY_B))})")[0]
    ok = total == sum_a == sum_b
    return check(11, "D", "Dollars are conserved when collapsing", "PASS" if ok else "FAIL",
                 "PASS if the sum of award-level net obligations equals the transaction-level total exactly, under "
                 "both award definitions.",
                 ("Collapsing to awards neither loses nor adds a cent." if ok else
                  "Collapsing changed the total; some rows were dropped or double counted."),
                 {"transaction_total": total, "award_total_by_a": sum_a, "award_total_by_b": sum_b,
                  "difference_a": total - sum_a, "difference_b": total - sum_b})


def check_12_negative_net(con, fy: int) -> dict:
    out = {}
    for label, keys in (("a", KEY_A), ("b", ", ".join(KEY_B))):
        n, neg_n, neg_sum, zero_n = one(con, f"""
            SELECT COUNT(*), COUNT(*) FILTER (WHERE net < 0), COALESCE(SUM(net) FILTER (WHERE net < 0), 0),
                   COUNT(*) FILTER (WHERE net = 0)
            FROM ({_award_nets(keys)})""")
        out[label] = {"awards": n, "negative_net_awards": neg_n, "negative_net_dollars": neg_sum,
                      "zero_net_awards": zero_n}
    largest = rows(con, f"""
        SELECT {KEY_A}, net, n FROM ({_award_nets(KEY_A)}) WHERE net < 0 ORDER BY net LIMIT {config.EXAMPLES_PER_CHECK}""")
    a = out["a"]
    status = "WARN" if a["negative_net_awards"] else "PASS"
    return check(12, "D", "Contracts with negative net", status,
                 "WARN if any award has a negative FY net (needs a team decision on treatment); PASS if none. "
                 "Uses definition (a); definition (b) shown alongside.",
                 (f"{a['negative_net_awards']:,} awards ({pct(a['negative_net_awards'], a['awards'])}) have a negative "
                  f"FY{fy} net totalling {money(a['negative_net_dollars'])}. This is FY{fy} activity only: multi-year "
                  "contracts also have transactions in other fiscal years' files, so a negative FY net usually means "
                  "money obligated in an earlier year was taken back this year."),
                 {"by_a": out["a"], "by_b": out["b"]},
                 {"largest_negative_examples_by_a": [{"contract_award_unique_key": k, "net": v, "transactions": n}
                                                      for k, v, n in largest],
                  "caveat": f"FY{fy} file only; other fiscal years' transactions for the same award are not included."})


# ---------------------------------------------------------------------------
# E. Outside checks
# ---------------------------------------------------------------------------

def check_13_gao(total: Decimal) -> dict:
    g = config.GAO_REFERENCE
    gap = total - g["figure"]
    rel = gap / g["figure"]
    if abs(rel) <= config.GAO_PASS_GAP:
        status = "PASS"
    elif abs(rel) <= config.GAO_WARN_GAP:
        status = "WARN"
    else:
        status = "FAIL"
    return check(13, "E", "Compare to GAO ($793B)", status,
                 f"PASS if |our total - GAO| / GAO <= {config.GAO_PASS_GAP:.0%}; WARN if <= {config.GAO_WARN_GAP:.0%}; "
                 "else FAIL. A gap is not automatically an error: GAO rounds to the nearest billion and uses an "
                 "earlier FPDS snapshot.",
                 f"Our total {billions(total)} vs GAO {billions(g['figure'])}: gap {billions(gap)} ({rel:+.2%}).",
                 {"our_total": total, "gao_figure": g["figure"], "gap": gap, "gap_share": rel},
                 {k: g[k] for k in ("citation", "url", "dashboard_url", "quote", "includes", "excludes", "notes", "verified")})


def check_14_api(con, api: dict | None, total: Decimal) -> dict:
    if api is None:
        return check(14, "E", "Compare to USAspending API", "SKIP",
                     "Optional; runs only with --api-check (or when a cached response exists).",
                     "Not run: no API response available.", {})
    ours = rows(con, """SELECT awarding_agency_name, awarding_agency_code, SUM(federal_action_obligation)
                        FROM b GROUP BY 1, 2""")
    ours_by_name = {(n or "").casefold(): (n, c, s or ZERO) for n, c, s in ours}
    api_total = sum((Decimal(r["amount"]) for r in api["results"]), ZERO)
    table, unmatched_api, worst_ok = [], [], True
    for r in api["results"]:
        key = (r.get("name") or "").casefold()
        mine = ours_by_name.pop(key, None)
        amt = Decimal(r["amount"])
        if mine is None:
            unmatched_api.append({"api_name": r.get("name"), "api_code": r.get("code"), "api_amount": amt})
            worst_ok = False
            continue
        diff = mine[2] - amt
        rel = share(diff, amt) if amt else None
        ok = abs(diff) <= config.API_AGENCY_PASS_ABS or (rel is not None and abs(rel) <= config.API_AGENCY_PASS_GAP)
        worst_ok &= ok
        table.append({"agency": mine[0], "code": mine[1], "api_abbreviation": r.get("code"), "file_amount": mine[2],
                      "api_amount": amt, "difference": diff, "difference_share": rel, "within_tolerance": ok})
    unmatched_file = [{"file_name": v[0], "file_code": v[1], "file_amount": v[2]} for v in ours_by_name.values()]
    if unmatched_file:
        worst_ok = False
    gap = total - api_total
    rel = share(gap, api_total)
    if abs(rel) <= config.API_TOTAL_PASS_GAP and worst_ok:
        status = "PASS"
    elif abs(rel) <= config.API_TOTAL_WARN_GAP:
        status = "WARN"
    else:
        status = "FAIL"
    table.sort(key=lambda d: -abs(d["difference"]))
    return check(14, "E", "Compare to USAspending API by agency", status,
                 f"PASS if the grand total is within {config.API_TOTAL_PASS_GAP:.1%} of the API and every agency "
                 f"matches by name within {config.API_AGENCY_PASS_GAP:.0%} or {money(config.API_AGENCY_PASS_ABS)}; "
                 f"WARN if the total is within {config.API_TOTAL_WARN_GAP:.0%}; else FAIL.",
                 (f"File {billions(total)} vs API {billions(api_total)} (gap {money(gap)}, {rel:+.4%}); "
                  f"{sum(not t['within_tolerance'] for t in table)} agencies outside tolerance, "
                  f"{len(unmatched_api) + len(unmatched_file)} unmatched."),
                 {"file_total": total, "api_total": api_total, "gap": gap, "gap_share": rel,
                  "agencies_compared": len(table),
                  "agencies_outside_tolerance": sum(not t["within_tolerance"] for t in table),
                  "unmatched_api_agencies": len(unmatched_api), "unmatched_file_agencies": len(unmatched_file)},
                 {"endpoint": api.get("endpoint"), "docs": api.get("docs"), "retrieved_at_utc": api.get("retrieved_at_utc"),
                  "request_body_page_1": api["pages"][0]["request"] if api.get("pages") else None,
                  "agencies": table, "unmatched_api": unmatched_api, "unmatched_file": unmatched_file})


# ---------------------------------------------------------------------------
# Supplementary facts (not pass/fail)
# ---------------------------------------------------------------------------

def supplementary(con, inventory: dict, layer_b: dict, audit: dict, layer_a_results: list[dict]) -> dict:
    # Evidence for the "data as of" question: latest FPDS modification timestamps.
    fmt_bad = one(con, r"""SELECT COUNT(*) FILTER (WHERE NOT regexp_full_match(last_modified_date,
                           '[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?\+00')) FROM a""")[0]
    latest = rows(con, """SELECT substr(last_modified_date, 1, 10) d, COUNT(*) FROM a GROUP BY 1 ORDER BY 1 DESC LIMIT 7""")
    max_lm, max_ir = one(con, "SELECT MAX(last_modified_date), MAX(initial_report_date) FROM a")
    composition = rows(con, """
        SELECT award_or_idv_flag, COALESCE(award_type_code, idv_type_code) AS type_code, COUNT(*), SUM(federal_action_obligation)
        FROM b GROUP BY 1, 2 ORDER BY 4 DESC NULLS LAST""")
    zip_members = [{"index": m.index, "name": m.name, "compressed_bytes": m.compressed_bytes,
                    "uncompressed_bytes": m.uncompressed_bytes, "crc32": m.crc32, "zip_entry_modified": m.modified,
                    "columns": len(m.header) if m.header else None} for m in inventory["members"]]
    return {
        "zip_members": zip_members,
        "headers_identical": inventory["headers_identical"],
        "header_mismatches": inventory["header_mismatches"],
        "duplicate_column_names": inventory["duplicate_column_names"],
        "column_count": len(inventory["columns"]),
        "as_of_evidence": {
            "zip_name_date": inventory["name"].get("data_as_of_date"),
            "member_name_dates": inventory["member_name_dates"],
            "max_last_modified_date": max_lm, "max_initial_report_date": max_ir,
            "last_modified_date_values_not_in_expected_format": fmt_bad,
            "rows_by_most_recent_last_modified_day": [{"day": d, "rows": n} for d, n in latest],
        },
        "layer_b_columns": layer_b["column_report"],
        "layer_b_cast_failure_examples": layer_b["cast_failure_examples"],
        "csv_anomalies": {
            "records_with_embedded_newlines": audit["total"]["records_with_embedded_newlines"],
            "malformed_records": audit["total"]["wrong_field_count"],
            "csv_parse_errors": audit["total"]["csv_errors"],
        },
        "composition_by_award_or_idv": [{"award_or_idv_flag": f, "type_code": t, "rows": n, "obligations": s or ZERO}
                                          for f, t, n, s in composition],
        "layer_a_files": layer_a_results,
    }


# ---------------------------------------------------------------------------
# Orchestration and report writing
# ---------------------------------------------------------------------------

def run_all(inventory: dict, layer_a_results: list[dict], layer_b: dict, audit: dict, fy: int,
            api: dict | None, log=print) -> dict:
    header = inventory["columns"]
    layer_a_files = [Path(r["parquet"]) for r in layer_a_results]
    con = connect()
    con.execute(f"CREATE VIEW a AS SELECT * FROM read_parquet({parquet_list_sql(layer_a_files)})")
    con.execute(f"CREATE VIEW b AS SELECT * FROM read_parquet('{layer_b['path']}')")
    checks = []
    steps = [
        lambda: check_1_row_counts(con, audit, layer_a_files),
        lambda: check_2_dollar_totals(con, audit),
        lambda: check_3_spot_check(con, audit, header),
        lambda: check_4_dates(con, fy),
        lambda: check_5_unique_keys(con),
        lambda: check_6_missing(con, header),
        lambda: check_7_negative_zero(con),
        lambda: check_8_by_agency(con),
        lambda: check_9_modifications(con),
        lambda: check_10_award_keys(con),
        lambda: check_11_conservation(con),
        lambda: check_12_negative_net(con, fy),
    ]
    for step in steps:
        c = step()
        log(f"  check {c['id']:>2} {c['status']:<4} {c['title']}")
        checks.append(c)
    total = one(con, "SELECT SUM(federal_action_obligation) FROM b")[0]
    for c in (check_13_gao(total), check_14_api(con, api, total)):
        log(f"  check {c['id']:>2} {c['status']:<4} {c['title']}")
        checks.append(c)
    supp = supplementary(con, inventory, layer_b, audit, layer_a_results)
    con.close()
    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "fiscal_year": fy,
        "source_zip": inventory["zip_path"],
        "grand_total_obligations": total,
        "row_count": audit["total"]["records"],
        "status_counts": dict(Counter(c["status"] for c in checks)),
        "checks": checks,
        "supplementary": supp,
    }


def _json_default(o):
    if isinstance(o, Decimal):
        return str(o)
    if isinstance(o, (date, datetime)):
        return o.isoformat()
    return str(o)


def write_json(result: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, default=_json_default, indent=1), encoding="utf-8")


def _fmt(v) -> str:
    if isinstance(v, Decimal):
        # Shares are small fractions; money has 2+ places and large magnitude.
        if abs(v) < 1 and v != 0 and v.as_tuple().exponent < -2:
            return f"{v:.4%}"
        return money(v)
    if isinstance(v, int) and not isinstance(v, bool):
        return f"{v:,}"
    return str(v)


def _numbers_md(numbers: dict) -> list[str]:
    out = []
    for k, v in numbers.items():
        if isinstance(v, dict):
            out.append(f"- **{k}**: " + "; ".join(f"{kk} = {_fmt(vv)}" for kk, vv in v.items()))
        else:
            out.append(f"- **{k}**: {_fmt(v)}")
    return out


def _table(rows_: list[dict], cols: list[str], fmt=None) -> list[str]:
    fmt = fmt or {}
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows_:
        cells = []
        for c in cols:
            v = r.get(c)
            cells.append(fmt[c](v) if c in fmt else ("" if v is None else _fmt(v)))
        out.append("| " + " | ".join(str(x).replace("|", "\\|").replace("\n", " ") for x in cells) + " |")
    return out


def write_markdown(result: dict, path: Path) -> None:
    fy = result["fiscal_year"]
    pshare = lambda v: "" if v is None else f"{Decimal(v):.2%}"  # noqa: E731
    L = [f"# FY{fy} contracts pilot: reconciliation report", "",
         f"Generated {result['generated_at_utc']} from `{Path(result['source_zip']).name}`. "
         f"Machine-readable version: `{path.with_suffix('.json').name}`.", "",
         f"**Grand total obligations:** {money(result['grand_total_obligations'])} "
         f"({billions(result['grand_total_obligations'])}) across **{result['row_count']:,}** transaction rows.", "",
         "## Summary", "", "| # | Check | Status | Result |", "|---|---|---|---|"]
    for c in result["checks"]:
        L.append(f"| {c['id']} | {c['title']} | **{c['status']}** | {c['meaning']} |")
    L += ["", "Status meanings: PASS = criterion met; WARN = needs a look or a team decision, not an error; "
          "FAIL = criterion not met; SKIP = optional check not run. Criteria were fixed before the data was examined.", ""]
    section_names = {"A": "A. Nothing lost in conversion", "B": "B. The file is what we think it is",
                     "C": "C. Dollars behave sensibly", "D": "D. Collapsing transactions to one net figure per award",
                     "E": "E. Outside checks"}
    current = None
    for c in result["checks"]:
        if c["section"] != current:
            current = c["section"]
            L += [f"## {section_names[current]}", ""]
        L += [f"### {c['id']}. {c['title']} - {c['status']}", "", c["meaning"], "",
              f"*Criterion:* {c['criterion']}", ""]
        L += _numbers_md(c["numbers"]) + [""]
        d = c["details"]
        if c["id"] == 1:
            L += _table(d["per_member"], ["member", "raw_csv_records", "layer_a_rows", "layer_b_rows",
                                          "layer_a_row_numbers_contiguous", "match"]) + [""]
        elif c["id"] == 2:
            L += _table(d["per_member"], ["member", "raw_csv_decimal_sum", "layer_a_sum", "layer_b_sum", "match"]) + [""]
        elif c["id"] == 3:
            L += ["Sampled rows:", ""] + _table(d["sampled_rows"], ["member", "row", "contract_transaction_unique_key"]) + [""]
            for kind in ("layer_a_mismatches", "layer_b_mismatches", "rows_not_found"):
                if d[kind]:
                    L += [f"{kind}:", "", "```", json.dumps(d[kind][:20], default=_json_default, indent=1), "```", ""]
        elif c["id"] in (4, 5) and d.get("examples"):
            L += ["Examples:", "", "```", json.dumps(d["examples"], default=_json_default, indent=1), "```", ""]
        elif c["id"] == 6:
            L += _table(d["columns"], ["column", "focus", "kind", "blank_or_null_rows", "row_share",
                                       "net_dollars_on_those_rows", "gross_dollar_share", "at_or_above_1pct"],
                        fmt={"row_share": pshare, "gross_dollar_share": pshare}) + [""]
        elif c["id"] == 8:
            L += _table(d["agencies"], ["awarding_agency_code", "awarding_agency_name", "rows", "obligations",
                                        "share_of_total"], fmt={"share_of_total": pshare}) + [""]
            if d["codes_with_multiple_names"]:
                L += ["Codes with more than one name:", "", "```",
                      json.dumps(d["codes_with_multiple_names"], indent=1), "```", ""]
        elif c["id"] == 9:
            L += ["Most common values:", ""]
            L += _table(d["top_values"], ["modification_number", "rows", "row_share", "obligations", "dollar_share"],
                        fmt={"row_share": pshare, "dollar_share": pshare}) + [""]
            L += [f"Value shapes ({d['shape_legend']}):", ""]
            L += _table(d["shapes"], ["shape", "distinct_values", "rows", "obligations"]) + [""]
        elif c["id"] == 10:
            for k in ("examples_b_group_with_several_a_keys", "examples_a_key_with_several_b_groups"):
                if d[k]:
                    L += [f"{k}:", "", "```", json.dumps(d[k], default=_json_default, indent=1), "```", ""]
        elif c["id"] == 12:
            L += [f"*Caveat:* {d['caveat']}", "", "Largest negative-net awards (definition a):", ""]
            L += _table(d["largest_negative_examples_by_a"], ["contract_award_unique_key", "net", "transactions"]) + [""]
        elif c["id"] == 13:
            L += [f"*Source:* {d['citation']} <{d['url']}> (dashboard: <{d['dashboard_url']}>)", "",
                  f"> {d['quote']}", "", "*Includes:*", ""] + [f"- {x}" for x in d["includes"]]
            L += ["", "*Excludes / not addressed:*", ""] + [f"- {x}" for x in d["excludes"]] + ["", f"*Note:* {d['notes']}", ""]
        elif c["id"] == 14 and d:
            L += [f"Endpoint `{d['endpoint']}` (docs: <{d['docs']}>), retrieved {d['retrieved_at_utc']}.", "",
                  "Request body (page 1):", "", "```json", json.dumps(d["request_body_page_1"], indent=1), "```", ""]
            L += _table(d["agencies"], ["agency", "code", "file_amount", "api_amount", "difference",
                                        "difference_share", "within_tolerance"],
                        fmt={"difference_share": pshare}) + [""]
            for k in ("unmatched_api", "unmatched_file"):
                if d[k]:
                    L += [f"{k}:", "", "```", json.dumps(d[k], default=_json_default, indent=1), "```", ""]
    s = result["supplementary"]
    L += ["## Supplementary facts", "", "### Zip members", ""]
    L += _table(s["zip_members"], ["index", "name", "compressed_bytes", "uncompressed_bytes", "crc32",
                                   "zip_entry_modified", "columns"]) + [""]
    L += [f"Headers identical across members: **{s['headers_identical']}** ({s['column_count']} columns). "
          f"Duplicate column names: {s['duplicate_column_names'] or 'none'}.", "",
          "### Data as-of evidence", "", "```", json.dumps(s["as_of_evidence"], default=_json_default, indent=1), "```", "",
          "### Layer B columns and casts", ""]
    L += _table(s["layer_b_columns"], ["column", "found", "requested_in_brief", "cast_to", "rule", "blank_in_source",
                                       "cast_failures", "whitespace_only_values",
                                       "values_with_leading_or_trailing_space"]) + [""]
    if s["layer_b_cast_failure_examples"]:
        L += ["Cast failure examples:", "", "```", json.dumps(s["layer_b_cast_failure_examples"], default=_json_default,
                                                               indent=1), "```", ""]
    L += ["### CSV anomalies", "", "```", json.dumps(s["csv_anomalies"], indent=1), "```", "",
          "### Composition by award vs. IDV", ""]
    L += _table(s["composition_by_award_or_idv"], ["award_or_idv_flag", "type_code", "rows", "obligations"]) + [""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
