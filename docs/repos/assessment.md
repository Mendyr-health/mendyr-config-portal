# Document assessment · restricted access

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
