# IRS Wage & Income Transcript Extractor

A Python-based tax automation tool designed to extract structured tax information from IRS Wage and Income (W&I) Transcript PDFs and export it to Excel for tax preparation and review.

## Project Status

In development — initial MVP requirements.

## Target Users

- Tax preparers
- Tax professionals processing IRS Wage and Income Transcripts

## Problem Statement

Manually entering tax information from IRS transcripts can be time-consuming and prone to data entry errors, particularly when taxpayers have:

- Form 1099-B: a large number of securities transactions.
- Form W-2G: a large number of gambling winnings records.

This project aims to reduce repetitive manual data entry, improve data accuracy, and streamline the tax preparation workflow.

## Input and Output

| Component | Description |
| --- | --- |
| Input | IRS Wage and Income Transcript PDF |
| Output | Excel workbook (.xlsx) |
| Supported documents (planned) | Form 1099-B and Form W-2G |

## Functional Requirements

### Form 1099-B — Securities Transactions

| Field | Description |
| --- | --- |
| Security description | Stock or other security name as reported |
| Date acquired | Acquisition date, including `VARIOUS` when reported |
| Date sold | Sale or disposition date |
| Holding period | Short-term, long-term, or unknown |
| Proceeds | Reported sales proceeds |
| Cost basis | Reported cost or other basis |
| Wash sale loss disallowed | Reported wash sale adjustment |

Preserve missing values rather than replacing them with zero. Preserve reported holding-period classifications and flag missing or inconsistent classifications for review.

### Form W-2G — Gambling Winnings

Proposed fields for the MVP, subject to availability in the transcript:

| Field | Description |
| --- | --- |
| Payer name | Casino or other gambling establishment |
| Date won | Date of winnings |
| Reportable winnings | Reported gambling winnings |
| Federal income tax withheld | Reported federal withholding |
| Type of wager | Gambling activity, if reported |

### Excel Export

The proposed workbook contains four worksheets:

| Worksheet | Purpose |
| --- | --- |
| 1099-B | Extracted securities transactions |
| W-2G | Extracted gambling winnings records |
| Summary | Record counts, monetary totals, and validation results |
| Exceptions | Records requiring manual review |

## Processing Workflow

```mermaid
flowchart TD
    A["IRS W&I Transcript PDF"] --> B[PDF Text Extraction]
    B --> C[Tax Form Identification]
    C --> D[Field Extraction and Parsing]
    D --> E[Data Cleaning and Validation]
    E --> F[Excel Export]
    E --> G[Exception Report]
```

## Data Validation and Reconciliation

The extracted results should be reconciled against the original transcript before use in tax preparation.

- Compare the number of extracted records with the original document by form type.
- Reconcile total proceeds, cost basis, and wash sale adjustments for Form 1099-B.
- Reconcile total reportable winnings and federal withholding for Form W-2G.
- Verify individual fields against source records and preserve source page references.
- Flag missing amounts and report incomplete totals separately.
- Test multi-page documents and records that span page boundaries.

## Exception Handling

The application should flag abnormal or incomplete records and generate an exception report for manual review.

Examples include missing cost basis, missing dates, unknown holding periods, unexpected document formats, invalid monetary values, potential duplicate records, and reconciliation discrepancies.

`VARIOUS` is a valid reported acquisition-date value and should not be treated as an error by itself. Potential duplicates should not be automatically deleted because distinct transactions may have identical values.

Each exception should include the form type, record identifier, source page, affected field, and reason for review where available.

## Proposed Technology Stack

- Python — application logic
- PyMuPDF or pdfplumber — PDF text extraction
- Regular expressions — document parsing
- Pandas — data cleaning and reconciliation
- Openpyxl — Excel export
- Pytest — automated testing

## MVP Acceptance Criteria

- [ ] Extract supported 1099-B and W-2G records from text-based transcript PDFs.
- [ ] Handle multiple pages and records spanning page boundaries.
- [ ] Preserve `VARIOUS` dates and missing values correctly.
- [ ] Export structured data to Excel.
- [ ] Reconcile record counts and monetary totals against the source document.
- [ ] Generate an exception report for records requiring review.
- [ ] Include automated tests using fictional test fixtures.

## Data Privacy and Security

IRS transcripts contain sensitive taxpayer information. Real transcripts and extracted taxpayer data must remain in a secure, authorized local environment outside the public repository. Do not commit real PDFs, extracted Excel files, sensitive logs, or taxpayer identifiers to GitHub. Public examples and test fixtures should contain only fictional data.

## Scope and Limitations

The initial MVP targets text-based IRS Wage and Income Transcript PDFs. Scanned documents requiring OCR, additional tax forms, and direct integration with tax preparation software are outside the initial scope.

The tool is intended to assist tax preparers with data extraction and review. It does not prepare or file tax returns, determine final tax treatment, or replace professional review. IRS transcript information may be incomplete and should be supplemented with original tax documents when necessary.

This is an independent project and is not affiliated with or endorsed by the IRS.
