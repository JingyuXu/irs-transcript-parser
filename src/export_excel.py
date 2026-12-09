"""Batch processing + Excel export (Project 1, Day 4).

Loops over every sample file in sample_data/, parses each with
parser.parse_transcript(), and exports output/transcript_results.xlsx
with three sheets:

- 1099-B:     one row per transaction, with source file
- Summary:    per-file record count and totals, flagging totals that
              are incomplete because some cost basis values are missing
- Exceptions: records needing manual review (unknown acquired date,
              missing cost basis, suspected duplicates)

Rules kept from the README:
- Missing cost basis stays empty, never 0.
- Suspected duplicates are flagged, never auto-deleted.
"""

from pathlib import Path

import pandas as pd

from parser import parse_transcript

BASE_DIR = Path(__file__).resolve().parent.parent
SAMPLE_DIR = BASE_DIR / "sample_data"
OUTPUT_FILE = BASE_DIR / "output" / "transcript_results.xlsx"


def collect_transactions(sample_dir=SAMPLE_DIR):
    """Parse every .txt sample and tag records with their source file."""
    records = []
    for path in sorted(sample_dir.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        for record in parse_transcript(text):
            records.append({"source_file": path.name, **record})
    return records


def build_summary(records):
    """Per-file totals grouped by gain/loss type and covered status.

    Proceeds and cost basis must not be summed across categories:
    Form 8949 separates short-term vs long-term, and basis reported
    to the IRS (covered) vs not reported (noncovered). Each
    combination gets its own summary row per transcript file.

    Totals use only present values; if any cost basis in the group
    is missing, that group's cost basis total is flagged incomplete
    instead of silently understating it.
    """
    rows = []
    groups = sorted(
        {
            (r["source_file"], r["type_of_gain_or_loss"], r["noncovered_security"])
            for r in records
        }
    )
    for source_file, gain_loss_type, noncovered in groups:
        group = [
            r
            for r in records
            if r["source_file"] == source_file
            and r["type_of_gain_or_loss"] == gain_loss_type
            and r["noncovered_security"] == noncovered
        ]
        missing_basis = sum(1 for r in group if r["cost_basis"] is None)
        rows.append(
            {
                "source_file": source_file,
                "type_of_gain_or_loss": gain_loss_type,
                "noncovered_security": noncovered,
                "record_count": len(group),
                "proceeds_total": sum(r["proceeds"] or 0 for r in group),
                "cost_basis_total": sum(
                    r["cost_basis"] for r in group if r["cost_basis"] is not None
                ),
                "cost_basis_incomplete": missing_basis > 0,
                "missing_cost_basis_count": missing_basis,
                "wash_sale_total": sum(
                    r["wash_sale_loss_disallowed"] or 0 for r in group
                ),
            }
        )
    return rows


def build_exceptions(records):
    """Records a human should review, with the reason."""
    exceptions = []

    for record in records:
        reasons = []
        if record["date_acquired_unknown"]:
            reasons.append(f"acquired date unknown ({record['date_acquired']})")
        if record["cost_basis"] is None:
            reasons.append("missing cost basis")
        if reasons:
            exceptions.append({**record, "reason": "; ".join(reasons)})

    # Suspected duplicates: identical key fields. Flag, never delete.
    seen = {}
    for record in records:
        key = (
            record["description"],
            record["date_acquired"],
            record["date_sold"],
            record["proceeds"],
            record["cost_basis"],
        )
        if key in seen:
            exceptions.append(
                {**record, "reason": "suspected duplicate of an earlier record"}
            )
        else:
            seen[key] = record

    return exceptions


def main():
    records = collect_transactions()
    if not records:
        print(f"No sample files found in {SAMPLE_DIR}")
        return

    summary = build_summary(records)
    exceptions = build_exceptions(records)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
        pd.DataFrame(records).to_excel(writer, sheet_name="1099-B", index=False)
        pd.DataFrame(summary).to_excel(writer, sheet_name="Summary", index=False)
        pd.DataFrame(exceptions).to_excel(
            writer, sheet_name="Exceptions", index=False
        )

    print(f"Processed {len({r['source_file'] for r in records})} files, "
          f"{len(records)} transactions, {len(exceptions)} exceptions.")
    print(f"Wrote {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
