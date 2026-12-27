# Document assessment · restricted access

## Architecture and tech stack

The restricted checkout contains a Python document-processing API. Keep its dependency pins, source locations, deployment topology and verification logic in the authorized workspace. Use this table to decide which technical layer to inspect without publishing the implementation.

| Layer | Technology family | Question to answer inside the restricted workspace |
|---|---|---|
| HTTP boundary | Python ASGI, FastAPI, Pydantic and multipart uploads | Which versioned schema accepts the file, and how are invalid input and access errors represented? |
| Input processing | PDF text extraction, raster rendering, image preprocessing and OCR | Does the input contain usable native text or require recognition? Test a text PDF and a scanned equivalent separately. |
| Structured data | Typed records, text matching and field validation | Where does a missing value first become an incorrect value? Compare a synthetic input with its normalized representation. |
| Decision and review | Evidence checks, assessment results and human review | Confirm which checks use test doubles and which decisions the core API persists. Verify the authorized integration before changing eligibility. |
| Reporting | Spreadsheet generation and file delivery | Compare the report to the same result version. Check access, identifiers with leading zeros and missing cells. |
| Runtime and testing | Containerized Python service and pytest | Inspect the active storage path and worker configuration. Test retrieval after restart and across processes before promising durable results. |

### Trace one request safely

In the authorized checkout, follow an upload through input validation, text acquisition, structured extraction, validation, assessment and report retrieval. Use a synthetic identifier to correlate the steps. Record which steps execute during the request, which run elsewhere and which state survives restart. A database or cache declared in a development stack does not by itself demonstrate that a request uses it.

For a public consumer change, document the expected result shape with fabricated values, timeout handling and the fallback review state. Verify the operator view and account permissions separately. Keep private test outputs and processing rules in the restricted repository.

## Feature entry points

For document recognition, extraction accuracy, verification scoring or report generation, request access to the assessment repository and read its current instructions and tests there. Keep implementation details in that checkout.

For a change to the operator review screen, begin in the [console](console.md). For who may approve a professional or how approval is stored, start in the [core API](core.md). Trace the actual caller before proposing changes across services. Check [mobile](mobile.md) when user-visible eligibility changes.

For a contract change, compare required fields, status values and error handling with authorized consumers. Test missing results, delayed responses and manual review using synthetic data. Verify that a failed check cannot silently grant approval. Keep documents, private URLs and internal scoring rules out of public issues and PRs.

## Agent decision checklist

| Symptom | First check | Required evidence |
|---|---|---|
| Upload fails before processing | Confirm the caller’s accepted file type, request size and multipart fields against the authorized API contract. | Synthetic valid file and a rejected invalid file with the expected status. |
| A field is wrong | Compare the synthetic input, recognized text and normalized value inside the restricted checkout. | Identify the first stage that diverges. Repeat with missing and ambiguous text. |
| Review status differs from a report | Compare the same assessment version with the operator decision and current account state. | Establish whether the discrepancy starts in the result, report rendering or approval workflow. |
| Report cannot be opened | Verify that the same authorized test user can retrieve the assessment and download its result. | Check file type, readable content and rejection of access by a different account. |

For a task spanning repositories, record only the public contract impact and tests in the public PR. Keep exact module paths, test fixtures, provider configuration and scoring logic in the restricted repo. If access is missing, describe the unverified boundary and finish the consumer checks that can be performed with synthetic responses.

## Naming examples

For public examples use synthetic names such as `sample_scan_01.pdf`. Inside the authorized Python checkout follow existing module conventions. Illustrative names include `report_export.py` for a module, `AssessmentSummary` for a response type, `generate_report` for a function and `test_report_preserves_leading_zeros` for a regression test. Name fields by meaning and units, such as `elapsed_ms`. Keep private provider names, identifiers and decision thresholds out of public Git metadata.

| Artifact | Example |
|---|---|
| Branch | `fix/preserve-report-identifiers` |
| Commit | `test(reporting): cover identifiers with leading zeros` |
| PR title | `fix(reporting): preserve leading zeros in exported identifiers` |
