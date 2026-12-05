# irs-transcript-parser
| Component | Description |
| --- | --- |
| Input | IRS Wage and Income Transcript PDF |
| Output | Excel workbook (.xlsx) |
| Supported documents (planned) | Form 1099-B and Form W-2G |
| Field | Description |
| --- | --- |
| Security description | Stock or other security name as reported |
| Date acquired | Acquisition date, including `VARIOUS` when reported |
| Date sold | Sale or disposition date |
| Holding period | Short-term, long-term, or unknown |
| Proceeds | Reported sales proceeds |
| Cost basis | Reported cost or other basis |
| Wash sale loss disallowed | Reported wash sale adjustment |
| Field | Description |
| --- | --- |
| Payer name | Casino or other gambling establishment |
| Date won | Date of winnings |
| Reportable winnings | Reported gambling winnings |
| Federal income tax withheld | Reported federal withholding |
| Type of wager | Gambling activity, if reported |
| Worksheet | Purpose |
| --- | --- |
| 1099-B | Extracted securities transactions |
| W-2G | Extracted gambling winnings records |
| Summary | Record counts, monetary totals, and validation results |
| Exceptions | Records requiring manual review |


