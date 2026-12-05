# Cloud beta acceptance report

Tested 4 December 2026. The Next.js production build passed locally and on Vercel. Thirteen backend tests passed on Windows and on the GitHub-hosted Ubuntu runner using a sandboxed browser. The employer fixture is a separate HTTP server that receives the browser-encoded multipart request. The test substitutes the Appwrite repository boundary and Google token exchange. [Linux test run](https://github.com/abhinav28birajdar/Nexaplyx.ai/actions/runs/47324808755)

| Check | Observed result |
| --- | --- |
| Research and résumé modes | Research read the fixture role. Résumé mode generated readable PDF and DOCX containing the verified facts. Neither sent an application. |
| Review and autonomous modes | Review paused before sending. After approval, the employer received one application including PDF bytes, name and email. Autonomous mode received one matching employer reference. |
| Missing information and revoked permissions | A required notice period paused the run. Supplying a valid answer resumed the same job. Revoking cloud processing prevented sending. |
| Uncertain submission | A successful HTTP response with ambiguous text produced an uncertain outcome. The workflow rejected a retry of a closed uncertain run. |
| Authorization and live browser | Anonymous API access was rejected. Missing owner records could not be opened. A viewer from a different origin or account received no frames. The authorized viewer received its own job-generation frame. |
| Migration | An authenticated encrypted fixture passed checksum and owner binding. A changed revision and wrong digest failed. Reimport reconciled the same private archive without queueing a job. |
| Gmail | The tested callback used read-only scope, PKCE, an owner-bound state and encrypted storage. A replay failed. Real Google consent and delivery remain unverified. |
| Public Greenhouse | The cloud worker read the Enterprise Account Manager posting and returned 7,859 characters. This was a read-only check. [Employer posting](https://job-boards.greenhouse.io/greenhouse/jobs/8354007) |
| NTT Workday R-147641 | The supplied application URL did not yield a single identifiable public description to the cloud worker. No candidate data was sent. |
| Web deployment | Vercel served the protected branch preview and the workspace diagnostics page. The production alias still serves v1.6.1. |

## Remaining acceptance work

The free Singapore Appwrite project now contains the 11 schema tables and private candidate file bucket. The console returned matching column types, sizes, indexes, enabled row security, and empty table-wide permissions for all 11. The bucket reported file security, encryption and antivirus enabled. The registered preview origin received the expected unauthenticated 401 from the regional account API with the correct CORS header.

Real Appwrite registration, row and file permissions, tenant isolation, transactions, restart recovery and realtime events require a provisioned project and two controlled test identities. The live worker and gateway require a Linux host. The owner selected a staged worker for this release. Live Gemini and Gmail each require their own provider configuration.

Career portal account creation and reuse, ordinary email activation, interactive JavaScript forms, verified Workday submission, automatic cross-portal discovery, and unattended inbox monitoring remain open. Browser-close and worker-crash recovery have a durable design but still need a deployed restart test. No real employer received an application during this audit.
