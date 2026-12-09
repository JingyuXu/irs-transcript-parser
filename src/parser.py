"""Parser v1 for IRS Wage & Income transcript text (Project 1, Day 3).

Reads a simulated transcript .txt file and extracts Form 1099-B
"Proceeds From Transactions" blocks. W-2G extraction is not
implemented yet; that section is ignored if present.

Design notes (from real transcript format):
- The "Wash Sale Loss Disallowed" line is absent when there is no wash
  sale, so it is optional and defaults to None.
- A record can split across a page break ("Page 19/46" footer), so
  page footers are stripped before parsing.
- The label "Proceeds:" appears twice per block: first the dollar
  amount, then Net/Gross. They are matched by order/context.
- Missing cost basis stays None, never 0.
- "00-00-0000" acquired date is preserved as-is and flagged.
"""

import json
import re
import sys
from pathlib import Path


def clean_lines(text):
    """Remove page footers and separator lines."""
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if re.fullmatch(r"Page \d+/\d+", stripped):
            continue
        if re.fullmatch(r"_{10,}", stripped):
            continue
        lines.append(line.rstrip())
    return lines


def money(value):
    """'$1,250.00' -> 1250.0 ; '' or None -> None (never 0)."""
    if value is None or value.strip() == "":
        return None
    return float(value.replace("$", "").replace(",", "").strip())


def field(block, label):
    """Return the value after 'Label:' on its line, or None if absent."""
    match = re.search(rf"^{re.escape(label)}:[ \t]*(.*)$", block, re.MULTILINE)
    if match is None:
        return None
    return match.group(1).strip()


def parse_1099b_block(block):
    # Checkbox text wraps over several lines before "Description:".
    checkbox_match = re.search(
        r"Applicable Check Box on Form 8949:\s*(.*?)\nDescription:",
        block,
        re.DOTALL,
    )
    checkbox = None
    if checkbox_match:
        checkbox = " ".join(checkbox_match.group(1).split())

    # "Proceeds:" appears twice: dollar amount first, Net/Gross second.
    proceeds_values = re.findall(r"^Proceeds:[ \t]*(.*)$", block, re.MULTILINE)
    proceeds_amount = proceeds_values[0] if proceeds_values else None
    proceeds_type = proceeds_values[1].strip() if len(proceeds_values) > 1 else None

    date_acquired = field(block, "Date Acquired")

    return {
        "description": field(block, "Description"),
        "date_acquired": date_acquired,
        "date_acquired_unknown": date_acquired in ("00-00-0000", "VARIOUS", "", None),
        "date_sold": field(block, "Date Sold or Disposed"),
        "proceeds": money(proceeds_amount),
        "cost_basis": money(field(block, "Cost or Basis")),
        # Line is absent when there is no wash sale -> None, not 0.
        "wash_sale_loss_disallowed": money(field(block, "Wash Sale Loss Disallowed")),
        "type_of_gain_or_loss": field(block, "Type of Gain or Loss Code"),
        "noncovered_security": field(block, "Noncovered Security Indicator") == "Checked",
        "proceeds_type": proceeds_type,
        "loss_not_allowed": field(block, "Loss Not Allowed Indicator") == "Checked",
        "form_8949_checkbox": checkbox,
    }


def parse_transcript(text):
    cleaned = "\n".join(clean_lines(text))

    # Split into 1099-B blocks; everything before the first header
    # (the simulated-data disclaimer) is discarded.
    # W-2G extraction is not implemented yet: ignore that section.
    cleaned = cleaned.split("Gambling Winnings")[0]

    parts = cleaned.split("Proceeds From Transactions")
    transactions = []
    for part in parts[1:]:
        if "Description:" in part:
            transactions.append(parse_1099b_block(part))

    return transactions


def main():
    path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).resolve().parent.parent
        / "sample_data"
        / "transcript_sample_01.txt"
    )
    result = parse_transcript(path.read_text(encoding="utf-8"))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
