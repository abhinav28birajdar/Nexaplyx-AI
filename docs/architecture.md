# Architecture, security and compatibility

## Runtime

Electron serves the React interface from local files in packaged builds. The sandboxed preload exposes one IPC bridge. The main process validates the sender, controls file dialogs, and starts the bundled FastAPI backend. Each launch creates a random API token and reserves a loopback-only port. The renderer receives neither the API token nor the stored Gemini key. Gemini configuration prompts for the key in a separate desktop dialog.

SQLite records profiles as timestamped versions and associates each job with the version used for preparation. It also records job state, events, Gemini token totals, and confirmation references. PDF documents and receipt screenshots are stored under the app data directory. The desktop polls activity and the latest permitted browser screenshot.

The backend reads Greenhouse job data through the public Job Board API with redirects disabled. Gemini returns analysis through a declared function. The backend validates that response and bounds fact indexes. Resume generation ranks existing candidate facts and writes those facts verbatim. The cover letter combines the extracted job title and company with up to three selected facts from the same verified profile version. Both documents can be opened from the shared Live Agent workspace. Web content and model outputs have no shell, account, credential, upload, or general browser authority.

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

The full production brief remains open. Work includes live portal automation, career accounts and session reuse, email activation, challenge takeover, live screening answers, eligibility and matching, comprehensive onboarding and candidate schemas, WebSocket streaming, reconciliation, backup and restore, and Windows clean-machine validation.

## Implementation checklist

- [x] Extend the existing local fixture to request a missing screening answer and reuse it on a later job after explicit opt-in.
- [x] Connect the screening checkpoint to the desktop and paired web workspace. Expose its status in Chrome.
- [x] Detect stale profile updates in the desktop and paired web workspace using the SQLite profile version.
- [x] Generate a role-specific cover letter PDF from verified profile facts and upload it after approval when the fixture requires it.
- [x] Show required technical skill coverage with profile evidence and list other required and preferred qualifications for candidate review.
- [x] Aggregate persisted application outcomes, verified receipts, document counts, and Gemini usage in the shared analytics view.
- [x] Build an interview practice plan from the saved job analysis and the application profile snapshot.
- [x] Reject replayed job commands and dashboard pairing requests within each Chrome session.
- [x] Transfer the saved candidate profile in a passphrase-encrypted file and preview imports before saving.
- [ ] Expand supported live portal operations and verify account activation with authorized Gmail access.
- [ ] Add the hosted web-to-extension bridge and offline PWA.
- [ ] Complete the remaining acceptance scenarios and validate the installer on a clean Windows machine.

## Integration references

- [Google GenAI Python SDK](https://googleapis.github.io/python-genai/)
- [Gemini function calling](https://ai.google.dev/gemini-api/docs/function-calling)
- [Chrome extension messaging](https://developer.chrome.com/docs/extensions/develop/concepts/messaging)
- [Chrome Native Messaging runtime API](https://developer.chrome.com/docs/extensions/reference/api/runtime#method-sendNativeMessage)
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
| Missing screening information | Fixture jobs 101 and 102 exercise the persistent answer checkpoint and opt-in reuse. The match is scoped to the exact question, fixture origin and verified profile version. Submission requires approval. |
| Application restart | Startup recovery converts interrupted preparation to paused and interrupted submission to uncertain. Preparation restarts from the posting when resumed. |
| Authentication challenge | Pending. |
| Gemini quota | A simulated quota error persisted an actionable failure, and retry successfully resumed preparation. |
| Duplicate or uncertain submission | Duplicate URLs rolled back the batch. A lost response after submission produced an uncertain record and blocked retry. |
| Prompt injection | Tests verify local authentication, accepted URL formats, supplied OAuth endpoints, and bounded Gemini fact selection with an untrusted posting. |

## Test results

The screening checkpoint and profile version changes passed the Windows suite with 15 tests passing and three opt-in live checks skipped. The screening test used real Chromium, synthetic candidate data, and a substituted Gemini response. The desktop renderer and hosted Next.js production builds succeeded. The Chrome companion smoke test saved a synthetic profile to the shared database and rejected a stale browser edit after the desktop API saved a newer version.

The extension ZIP was rebuilt. In a separate Chromium smoke test, the unpacked extension launched the frozen Native Messaging host, paired with the local agent, read status, and honored session revocation.

The unpacked Windows desktop build started its bundled backend and saved a synthetic verified profile through the desktop UI.

The unsigned NSIS installer was rebuilt from the verified desktop build. Its SHA-256 is `7F9D5175D8915A438EAD885A3C7703CFCC985E602D8C1129DAD315CCBF55BD41`. Installation on a clean Windows image remains pending.

The cover-letter change passed 16 Windows tests with three opt-in live checks skipped. The fixture test opened the generated PDF, verified that it used only selected profile facts, and obtained a portal receipt after both required PDFs were uploaded with approval. The updated unpacked desktop build passed its startup and profile smoke test. The updated unsigned installer SHA-256 is `A675859E996874E759A300682FB3BF8329FBFCA91CB00D81F975B47E1F09AE92`.

Skill coverage passed the isolated Windows suite with 17 tests passing and three opt-in live checks skipped. A separate Chrome check displayed the score, quoted profile evidence, a missing skill mention, and both qualification groups for a synthetic job. The score covers technical skill mentions. Candidates review the context and the other qualifications.

The matching build passed the unpacked desktop startup and profile smoke test. The updated unsigned installer SHA-256 is `7434D7512D117CAF52591058EA30A60E0F74BED2F2C74CB8F41302C2BD2D8A2B`.

Application analytics passed 18 Windows tests with three opt-in live checks skipped. The paired Chrome workspace recorded an interview outcome and showed it in the dashboard while the application still had no portal receipt. The response rate uses current recorded outcomes and verified submissions as its population. Gemini usage shows recorded token and request totals by model.

The analytics build passed the unpacked desktop startup and profile smoke test. The updated unsigned installer SHA-256 is `2B33A61067A2A3BCC3C1FD379A8C74D441C95D1D221FFA5027620D9317534C62`.

Interview Prep passed 19 Windows tests with three opt-in live checks skipped. A paired Chrome workspace opened a practice plan for a synthetic recorded application and used its checklist. The authenticated route uses the saved job analysis and original verified profile version. Plan generation runs locally, and checklist selections are kept while the plan is open.

The interview preparation build passed the unpacked desktop startup and profile smoke test. The updated unsigned installer SHA-256 is `F270E5D5247A93E92CC6559DFDAD488993D3D89D3C15BE3BA457036CEA73C168`.

Chrome command replay protection passed 20 Windows tests with three opt-in live checks skipped. Chromium rejected a repeated dashboard request through the frozen Native Messaging host and honored revocation. The unpacked desktop startup check passed. The updated unsigned installer SHA-256 is `4812748A69CA96D7A300A351E29CCAE4CC62B1DE55A422DF6BF6C06DFF640336`.

Encrypted profile transfer passed 21 Windows tests with three opt-in live checks skipped. The suite checked authenticated access, distinct ciphertext on repeated exports, wrong-passphrase and tamper rejection, and preview without a profile write. The paired Chrome companion completed an export and import using a synthetic profile.

The Chrome transfer round trip also passed with the frozen Windows backend and bundled renderer. The updated unsigned installer SHA-256 is `5191A21FE7E5C85ED5B1B83245164673838E5F48E7964A29F41613C2EC3E5C27`.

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

### Desktop and Chrome extension 1.4.0

| Surface | Local-agent connection | Supported operations |
| --- | --- | --- |
| Windows desktop | Per-launch loopback bearer token | Candidate profile, Gemini configuration, Gmail setup, application queue, browser assistance, and synthetic fixture approvals |
| Paired local web workspace | Single-use pairing link and HttpOnly session | Same profile, jobs, resume files, and approval state as desktop |
| Chrome extension | Manifest V3 Native Messaging host, exact extension origin, single-use desktop code, scoped session | Readiness, recent jobs and status, start, pause, resume, and opening the paired local dashboard |
| Hosted Next.js app | Hosted job lookup and browser-local tracker | Public posting imports and printable candidate profile |

The Chrome host uses a little-endian length prefix, a 16 KiB frame limit, versioned requests, and correlated response IDs. Its process relays only to the current loopback endpoint using a separate per-launch native token. The token lives under the local Windows user's app data directory and is scoped to the Chrome dispatch endpoint. A desktop-issued pairing code is single-use and expires after two minutes. Paired sessions can be revoked in the desktop and expire after 12 hours or when the agent restarts. The agent reserves each job command and dashboard request ID before dispatch. A repeated ID is rejected for the rest of that session. Each session accepts up to 4,096 such requests, after which the user must pair again to issue more commands. Chrome keeps its session in extension session storage. No webpage messaging, content injection, password access, or unrestricted browsing permissions are enabled.

The synthetic end-to-end test starts a job through the Chrome API, reaches the approval checkpoint, approves through a paired web session, and sees the verified confirmation through Chrome. The original fixture tests cover first-time registration, activation, resume upload, duplicate prevention, and account reuse.

The full brief remains open. Live Greenhouse coverage is assisted; live account creation, Gmail-driven activation, CAPTCHA/MFA recovery, employer-specific screening, and live autonomous submission remain pending. The production hosted app uses its own browser-local tracker. The local web workspace and Chrome extension share the Windows agent.

After preparing a hosted Greenhouse job, the local agent leaves it ready for review and prepares the next queued posting. The agent stops after an interrupted submission so an uncertain application can be verified before further action.

The hosted PWA uses a Next.js manifest and standalone display. Its service worker caches the offline reconnect page only. Job lookup responses and candidate or application data do not go into the service-worker cache.
- Verification on Windows: 13 backend tests passed and three credential-dependent live checks were skipped. The cross-interface test also passed after adding browser approval and receipt verification.
- An isolated Windows Chromium profile loaded the unpacked extension and launched the frozen Native Messaging host. It paired, read local status, and lost access after revocation. The frozen executable rejected an unapproved extension origin and produced a framed offline response for its approved origin.
- The unsigned Windows installer built successfully. The packaged app started its backend, saved a synthetic profile, and displayed Chrome pairing and revocation controls. The Chrome ZIP's extension ID matches the packaged Native Messaging manifest.
