# Architecture, security and compatibility

## Runtime

Electron serves the React interface from local files in packaged builds. The sandboxed preload exposes one IPC bridge. The main process validates the sender, controls file dialogs, and starts the bundled FastAPI backend. Each launch creates a random API token and reserves a loopback-only port. The renderer receives neither the API token nor the stored Gemini key. Gemini configuration prompts for the key in a separate desktop dialog.

SQLite records profiles as timestamped versions and associates each job with the version used for preparation. It also records job state, events, Gemini token totals, and confirmation references. PDF documents and receipt screenshots are stored under the app data directory. The desktop polls activity and the latest permitted browser screenshot.

The backend reads Greenhouse job data through the public Job Board API with redirects disabled. Gemini returns analysis through a declared function. The backend validates that response and bounds fact indexes. Resume generation ranks existing candidate facts and writes those facts verbatim. Web content and model outputs have no shell, account, credential, upload, or general browser authority.

The hosted Greenhouse assistant opens Microsoft Edge with an isolated context. It validates the selected posting and confirms the three specific contact fields before filling the two user-confirmed names and the email from the associated profile version. During preparation, it blocks non-GET/HEAD requests, WebSockets, and navigation to other postings. It releases the page to the user after preparation, so the user can upload the generated PDF, answer screening questions, and submit.

The local recruitment fixture has a dedicated Playwright adapter. It scopes requests to the fixture origin, registers or signs in with a fixture credential, opens the simulated activation link, fills labeled fields, uploads the generated PDF, and verifies the receipt reference. The adapter uses the credential store to reuse the same account across jobs. The SQLite transition to submitting precedes the click. If the run or app stops during submission, the record becomes uncertain and cannot be retried. Interrupted preparation restarts from the posting. The fixture is excluded from the packaged product.

## Local data and credentials

Windows Credential Manager stores the Gemini key and Gmail credential. The profile, generated files, and database are ordinary files protected by the Windows user account's filesystem permissions. They are not encrypted by NEXAPLYX AI. Gemini receives the job text and profile facts selected for processing. Gmail OAuth uses read-only scope with Google endpoints and PKCE. Gmail message headers are shown on demand and do not change job status.

## Compatibility

| Target | Implemented workflow | Verification |
| --- | --- | --- |
| Local recruitment fixture | Analyze, generate PDF, register and activate an account, reuse it on a second job, fill two-step form, upload, submit after approval, capture receipt and screenshot | Real Chromium and synthetic candidates in automated tests. Gemini is substituted in those tests. |
| Hosted Greenhouse job boards | Read the posting, analyze, generate PDF, and assist with first name, last name, and email in Edge | Synthetic browser tests verified filling and posting scope. A read-only public posting check verified that all three labels were present. |
| Workday, Lever, SmartRecruiters, and custom portals | No adapter in this build | Unverified. |

The full production brief remains open. Work includes live portal automation, career accounts and session reuse, email activation, challenge takeover, screening answers, eligibility and matching, cover letters, comprehensive onboarding and candidate schemas, WebSocket streaming, reconciliation, backup and restore, and Windows clean-machine validation.

## Integration references

- [Google GenAI Python SDK](https://googleapis.github.io/python-genai/)
- [Google Desktop OAuth](https://developers.google.com/identity/protocols/oauth2/native-app)
- [Gmail API](https://developers.google.com/workspace/gmail/api/guides)
- [Greenhouse Job Board API](https://docs.greenhouse.io/job-board.html)
- [Playwright Python](https://playwright.dev/python/)
- [Electron security](https://www.electronjs.org/docs/latest/tutorial/security)
- [Electron Builder](https://www.electron.build/)

## Acceptance coverage

| Scenario | Observed result |
| --- | --- |
| First application | A synthetic profile produced a real PDF. Chromium filled two pages, uploaded the PDF, and captured a verified fixture receipt after approval. The adapter registered and activated the synthetic account through the fixture outbox. |
| Existing account | A second job reused the registered account and received a distinct verified receipt. |
| Missing screening information | Pending. |
| Application restart | Startup recovery converts interrupted preparation to paused and interrupted submission to uncertain. Preparation restarts from the posting when resumed. |
| Authentication challenge | Pending. |
| Gemini quota | A simulated quota error persisted an actionable failure, and retry successfully resumed preparation. |
| Duplicate or uncertain submission | Duplicate URLs rolled back the batch. A lost response after submission produced an uncertain record and blocked retry. |
| Prompt injection | Tests verify local authentication, accepted URL formats, supplied OAuth endpoints, and bounded Gemini fact selection with an untrusted posting. |

## Test results

- Automated suite on Windows with Python 3.12 and real headless Chromium. Nine tests passed and three live checks were skipped by default.
- The opt-in Greenhouse test retrieved the public [Software Engineer posting](https://job-boards.greenhouse.io/greenhouse/jobs/8357016) through the same read adapter used by the application. It made no submission.
- The PyInstaller backend started independently and passed the authenticated and unauthenticated loopback health checks.
- Live Gemini and Gmail checks require user-configured credentials and remain unverified.
- The unpacked Windows application rendered its dashboard, connected to its bundled backend without a terminal, and persisted a synthetic verified profile through the desktop interface.
- Electron Builder produced the unsigned NSIS installer at `release/NexaplyxAI-Setup.exe`. The install and uninstall sequence on a clean Windows image is pending.
- The packaged Chromium executable launched and rendered a test page. The version 1.1.0 installer SHA-256 was `4BB7F485ED0A96AA7905432C609F0273DBE17DDB1CB477B9147692D6C17B8590`.

### Version 1.2.0

- Eleven automated tests passed and three opt-in tests were skipped. A separate read-only Microsoft Edge check found the three supported contact fields on a live Greenhouse posting.
- The assistant has no live submit step. The user completes screening, uploads the document, and submits in Edge. Live receipt detection and other portal adapters remain pending.

- The unsigned 1.2.0 installer is `release/NexaplyxAI-Setup.exe`. SHA-256 `7015B756748D70F1B6AA6CD2EE450156CEBDC0DB9B874BFC07A82D7365A2CD2F`.
- The unpacked 1.2.0 app launched its bundled backend, persisted a synthetic profile, and opened the Greenhouse contact confirmation dialog.


### Version 1.3.0

The local web companion serves the same renderer and API through a loopback-only address. The desktop issues a short-lived, single-use pairing code. The browser exchanges it for a temporary HttpOnly session. Browser state-changing requests require a same-origin request and dedicated request header. Desktop and browser use the same single-user SQLite database. Chrome stores the pairing session and interface preferences. Candidate data remains in the app's local store.

The Greenhouse assistant can select only the generated resume bound to the application, after the user opts in. It requires an unambiguous, empty resume field and checks the selected filename. The user reviews the attachment and submits manually. The adapter does not create live career accounts or perform live email activation. Gmail connection uses Google's Desktop OAuth consent.

Twelve automated tests passed and three opt-in tests were skipped. The Chrome smoke test paired and wrote a synthetic candidate profile that the desktop API could read.

A read-only Chrome check found exactly one supported resume control on the public Greenhouse sample. No data was entered and no resume was sent.
