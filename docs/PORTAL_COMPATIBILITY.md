# Recruitment portal compatibility

A posting import, a completed form, and a verified submission are separate outcomes. An employer can publish a readable role while requiring an interactive account, JavaScript widget or declaration on the application. Record the highest observed outcome for the exact posting, worker build and test account.

## Historical evidence

These observations were recorded for v1.6.1 or earlier. The Windows worker, local fixture and browser extension used in those checks differ from the cloud worker on this branch. The table identifies reusable evidence and the remaining cloud checks. [Archived release audit](https://github.com/abhinav28birajdar/Nexaplyx.ai/blob/v1.6.1/docs/portal-compatibility.md)

| Employer platform | Previously observed result | Cloud verification needed |
| --- | --- | --- |
| Greenhouse | On 2 December 2026, the previous web tracker imported Greenhouse's Enterprise Account Manager posting and its desktop worker prepared PDFs. | Read a currently active posting from the deployed worker. Exercise questions, uploads and a receipt in an authorized test board before claiming submission support. |
| Lever | The previous public API reader imported the description of a Palantir posting. | Verify live read, hosted form behavior, file acceptance and a receipt separately. |
| Ashby | The previous reader found the exact advertised role in a public board feed. | Verify a cloud read and, where authorized, application handling in a test board. |
| SmartRecruiters | A previous public read retrieved a Bosch role. | Verify a current job ID. Test hosted form behavior independently of posting import. |
| Workday | The NTT R-147641 role produced documents in the 30 November 2026 desktop check. The employer's page displayed a missing-page message on 2 December. | Select an active role for read-only verification. A tenant-specific workflow needs its own account, session and form tests. |
| Native HTML employer form | A controlled HTTP employer accepted contact fields, real PDF bytes, dropdown and radio values, and a multiline screening answer, then returned one application reference. | Repeat with the cloud transport, persistent Appwrite state, consent checks and a second independent account. |
| Development recruitment portal | The previous synthetic portal exercised registration, ordinary simulated activation, account reuse, multipage completion, PDF upload and a server-issued fixture receipt. | Run the cloud acceptance suite. Keep fixture activation, fixture receipts and any substituted services labeled in test reports. |
| SAP SuccessFactors, Oracle Recruiting Cloud, iCIMS, Taleo, BambooHR, Recruitee and Jobvite | The archived audit recorded no live adapter verification. | Establish one test authorization and compatibility report per supported product and form variant. |

## Cloud evidence

At the start of the migration on 4 December 2026, the prior reports contained no live employer submission from the new Appwrite-backed cloud worker. Add cloud run results to the release test report with the commit, environment, date, portal, actions executed, actual result and dependencies used. Keep credentials, applicant details, private job URLs and receipt contents out of shared reports.

- **Posting read** requires a returned advertised title and description for the specified job. A saved URL alone is insufficient.
- **Preparation** requires opening the generated files and verifying that candidate statements trace to the selected verified profile version.
- **Form completion** requires checking the actual control values and accepted file uploads. A screen capture alone cannot establish employer receipt.
- **Submission** requires a matching employer confirmation, durable evidence, and reconciliation of ambiguous responses. Record an uncertain outcome if a connection drops after sending or if the reported receipt belongs to another opening.
- **Dynamic or authenticated forms** need tests for redirects, changing questions, account reuse, session expiration and security challenges. A missing fact, declaration, CAPTCHA or MFA prompt needs an explicit intervention.
- **Production authorization** applies to a specific employer workflow. Use read-only checks for public postings and a cooperating test tenant or dedicated recruitment fixture for end-to-end sends.
