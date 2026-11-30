# Cross-portal application audit

Reviewed on 30 November 2026 against the supplied 71-section *Fully Autonomous Job Application Agent* brief. The previous [57-section audit](application-audit.md) records the earlier baseline.

## Which applications can run

Paste a public HTTPS job link in the Windows dashboard. The worker reads a published role, prepares PDFs using the profile version selected for the job, and records progress locally. Choose Research to read a posting, Resume to prepare PDFs, or Review to approve before sending. Choosing Autonomous authorizes sending verified fields and requested PDFs on supported forms.

| Portal or form | Posting import | Application action | Verification |
| --- | --- | --- | --- |
| Greenhouse hosted boards | Public Job Board API | Assisted Edge contact filling and optional resume attachment. Candidate handles custom questions and final submission. | Previous live read and field inspection. Browser assistance has a controlled regression test. |
| Lever | Public Postings API. Recognizes a job URL or its apply link. | Prepares documents and opens the hosted form for completion. Chrome assistance depends on the page fields. | Live Palantir posting read and a controlled URL routing test. |
| Ashby | Public board feed filtered to the exact listed job. Recognizes the application link. | Prepares documents and hands off to the hosted form. | Live Ashby posting read and a controlled URL routing test. |
| SmartRecruiters | Public posting API scoped to company and advertised job ID. | Prepares documents and hands off to the hosted form. | Live Bosch posting read and a controlled URL routing test. |
| Workday | Generic reader when the job details are present in the public response. | Interactive form, authentication and security checks require the employer's browser. | The supplied NTT *Associate Software Development Engineer* application URL returned a description. Read-only form inspection found no supported form. |
| Custom employer site with a standard HTML form | A single structured posting, identifiable description or directly named application form. | Validates fields, fills contact data, attaches requested PDFs, sends once and saves an explicit receipt. | Chromium and a local HTTP employer received multipart PDF bytes. Both opt-in and per-job approval paths were exercised. |
| SAP SuccessFactors, Oracle Recruiting Cloud, iCIMS, Taleo, BambooHR, Recruitee and Jobvite | Public links enter the generic reader. Extraction depends on the response. | Generic form rules apply. Candidate can open the original link from the tracker. | Dedicated adapters and live compatibility on these seven systems remain unverified. |
| Development recruitment portal | Dedicated fixture reader | Synthetic registration, activation, account reuse, screening, multi-page completion, upload and receipt. | Local browser suite. Gemini analysis and activation mail are simulated. |

Live examples used public reads only. [Lever posting](https://jobs.lever.co/palantir/6ed76ce8-4156-4b60-b120-403538bd66cd) · [Ashby posting](https://jobs.ashbyhq.com/Ashby/7458d4e9-da2e-47bd-98cb-adfda43d42b2) · [SmartRecruiters posting](https://jobs.smartrecruiters.com/BoschGroup/744000164171864) · [NTT Workday application](https://nttlimited.wd3.myworkdayjobs.com/en-US/ntt_careers/job/hyderabad/Associate-Software-Development-Engineer_R-147641/apply/applyManually)

### What the worker recognizes

- A native application can have up to ten same-origin pages with recognized Next or Continue controls and one final submission. The worker validates names, email, supported professional fields, user-supplied screening answers and requested PDF uploads. A receipt needs an affirmative response and one application reference.
- A session, script-dependent form, security challenge, declaration, unsupported question, changed posting, ambiguous field or unsupported file type sends the job to the user for completion. After sending, an unclear response leaves the job in **Submission uncertain**. The worker does not replay it.
- In Chrome, invoke the paired extension on the tracked URL or its matching application path. Separate actions fill empty, uniquely labeled contact, professional and education inputs on recognized application forms or wizard steps, and share the job's generated resume with a single identifiable file input. A site can start uploading as soon as a file is selected. Larger files can be attached directly from the dashboard. Dynamic portals need their own browser test before claiming field-level support.
- On the production hosted tracker, **Open in local agent** opens a draft in the Chrome extension. The candidate starts it there. The local dashboard shows the worker's progress and receipts. The standalone tracker supports browser storage or an encrypted account workspace. A signed-in user can queue a posting for review on a paired Windows computer.

## Audit of the wider brief

| Sections | Working coverage | Open requirements |
| --- | --- | --- |
| 1–8 · Product, architecture, surfaces and design | Windows worker, local dashboard, Chrome companion, Next.js tracker, branding and themes | Fully hosted execution and several requested application pages |
| 9–14 · Onboarding, profile, storage and synchronization | Versioned verified profiles, contact, education and professional fields, local SQLite, encrypted profile transfer, account workspace and conflict handling | Full profile schema and syncing desktop profiles, files and credentials across devices |
| 15–23 · Gemini, agents, browser and posting analysis | Structured job analysis, local skill matching, browser and provider readers, queue controls and event history | Full dynamic tool registry, general browser planning, eligibility rules and continuous live workspace |
| 24–30 · Documents, accounts and mail | Generated resume and cover letter, fixture registration and reuse, optional read-only Gmail connection | Full Resume Studio, employer account and session management, real email activation |
| 31–40 · Fields, portal adapters, modes and sending | Cross-portal field assistance, PDF upload, four application modes, multi-step native forms, scoped screening answers, submission intent and receipt checks | Authenticated interactive forms, complex custom widgets, and additional screening fields |
| 41–49 · Mail, tracking, discovery and queue | Local tracker, manual recruiting outcomes, encrypted remote queue, duplicate checks, selected notifications, analytics and interview preparation | Discovery, email-to-job reconciliation, remote notifications and reconciliation of uncertain submissions |
| 50–58 · Data, APIs, security, privacy and recovery | Authenticated local routes, scoped Chrome commands, profile pinning, local evidence selection, conservative recovery | WebSocket event contracts and recovery inside interactive employer sessions |
| 59–64 · Hosting, scripts, installer and testing | Vercel web project, Windows packaging, extension packaging, CI and controlled test portals | Always-on worker hosting, real mailbox onboarding and clean-machine upgrade coverage |
| 65–71 · Acceptance, phases and deliverables | Local functional tests and compatibility evidence above | Complete production acceptance depends on the open capabilities below |

### Acceptance tests from section 65

| Tests | Evidence | Outstanding gate |
| --- | --- | --- |
| 1–4 | Versioned profile, document import, synthetic fixture application, fixture account reuse and missing screening answer tests | Clean onboarding with live Gemini and a real mailbox, plus end-to-end notification |
| 5–7 | Unsupported forms hand off. A controlled server accepts the application then drops the connection. The worker marks it uncertain and blocks a second URL for that posting. Receipt tests also exercise ambiguous and negative responses. | Interactive challenge completion and resuming at the exact browser checkpoint |
| 8–9 | Chrome pairs with a local agent. Scoped form actions, Chrome field filling, PDF selection and local review are exercised. Hosted site can open a draft. | A full application on an interactive live employer through the hosted site |
| 10–12 | Web Crypto, database revision conflicts, cross-account isolation, encrypted queue delivery, worker revocation and local receipt deduplication have tests. | Two real user devices with a confirmed email account |
| 13–14 | A substituted Gemini client checks that the payload contains only posting text. Model-supplied fact IDs are ignored. The deterministic workflow chooses available actions. | Live model behavior across adversarial postings and validation of any future paid-data mode |
| 15 | Local Windows packaging and desktop smoke tests can run against the built application. | Clean installation, upgrade and removal on a separate supported Windows machine |

Run the Windows suite with `pwsh -File scripts/test.ps1`. For a repeatable read-only live check, set `NEXAPLYX_LIVE_POSTING_URL` and run `python -m pytest backend/tests/test_live.py -k public_posting_read` in the configured backend environment.

The public provider readers use documented posting interfaces. [Lever Postings API](https://github.com/lever/postings-api) · [Ashby Job Postings API](https://developers.ashbyhq.com/docs/public-job-posting-api) · [SmartRecruiters Posting API](https://developers.smartrecruiters.com/docs/posting-api)

## Version 1.6 verification

The database suite exercises account isolation, concurrent revision conflicts, worker capabilities and revocation. The Windows suite includes a controlled two-page form with a screening pause, genuine PDFs and a final receipt, plus duplicate cloud delivery, research-only and resume-only runs. A real production signup, confirmed password login, web-to-desktop request for the NTT posting, local PDF generation, cloud status update and worker revocation passed. The Windows suite passed 43 tests with Workday and Greenhouse reads enabled. Live Gemini inference and Gmail access still require working provider credentials.

## Version 1.5 verification

The Windows backend suite passed 38 tests with read-only live Workday and Greenhouse checks enabled. Live Gemini and Gmail checks were excluded from that count. Separate tests exercised the unpacked desktop, frozen Native Messaging host, Chrome pairing and revocation, encrypted profile transfer, PWA offline recovery, and the published tracker's handoff to the real extension.

The production tracker imported descriptions for the Lever, Ashby and SmartRecruiters examples above. It saved the supplied Workday application as a link. The Windows reader retrieved the Workday description from the same URL. Employer submissions were exercised using controlled servers and synthetic applicants.
