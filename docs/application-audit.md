# NEXAPLYX AI application audit

This is the historical audit of the 57-section brief. The [cross-portal audit](portal-compatibility.md) covers the newer 71-section brief and current portal support.

**Decision, 29 November 2026.** The current application supports preparing and tracking applications. It falls short of the brief’s production acceptance gate for autonomous submission. A real employer posting reaches a manual handoff. The automated registration-to-receipt path runs against the local recruitment test portal. Its end-to-end tests substitute Gemini analysis and exercise actual browser interactions.

**Scope.** This review covers the local working tree based on commit `5931bed`, including the local PWA and queue changes. The baseline is the supplied 57-section *Fully Autonomous AI Job Application Platform* brief, SHA-256 `FD2B307E2ED981349806712964161588DC43498C1A6B6C7B2BAA1B54E17BA785`. Build and test results below describe this checkout. Production Vercel and previously packaged installers can contain earlier revisions.

## Release blockers

| Priority | Finding and consequence | Evidence | Acceptance needed |
| --- | --- | --- | --- |
| Critical | Greenhouse preparation ends in the `manual` state. Automatic submission requires both a test-portal job and the `review` state. The user completes the actual employer form and obtains its receipt. | [Workflow](../backend/workflow.py), [Greenhouse assistant](../backend/greenhouse_assist.py) | Demonstrate a permitted employer integration from verified applicant data through an independently observed receipt, including uncertain-result handling. |
| High | The Gemini request includes the verified facts list. A user can enter contact or other private data in this free-text field. Profile verification alone does not implement the brief’s sanitized mode or its separate authorization for external personal-data processing. | [Analysis request](../backend/integrations.py), [profile model](../backend/main.py) | Test outgoing requests with distinctive private values and verify their exclusion in sanitized mode. |
| High | The hosted workspace saves jobs and profiles in browser storage. Worker pairing is available on loopback. A user on another device cannot dispatch a job to the desktop or recover a queued remote job after the worker reconnects. | [Hosted workspace](../web-app/app/page.tsx), [local pairing](../backend/web_companion.py) | Verify authenticated remote dispatch, two-user isolation, offline queuing, reconnection, and conflict handling. |
| High | Credentials use the OS keyring and profile exports use authenticated encryption. Active SQLite records, generated documents and receipt files rely on filesystem permissions. | [Store](../backend/store.py), [profile export](../backend/profile_backup.py), [privacy notice](../PRIVACY.md) | Implement and verify the brief’s at-rest protection for sensitive working data and document its key lifecycle. |
| High | Gmail retrieves recent matching message headers. There is no production path to associate a particular message with a job, activate a portal account, or reconcile an uncertain submission. | [Gmail integration](../backend/integrations.py), [fixture activation and receipt](../backend/browser.py) | Verify correlation across two applications with similar confirmation messages and preserve uncertainty when evidence is ambiguous. |

## Requirements coverage

The section numbers below refer to the supplied brief. “Partial” means a functioning subset exists. A build artifact, dependency, or passing fixture alone does not establish end-to-end production support.

| Sections | Working evidence | Remaining requirement or verification |
| --- | --- | --- |
| 1–3 · Product and clients | Windows app, Next.js app, paired local web view, Chrome popup and side panel exist. | Full production journey, shared hosted execution, and the requested tagline across the product are incomplete. |
| 4–6 · Stack and architecture | Electron, Vite, Next.js, React, FastAPI, SQLite, GenAI and Playwright are in use. Separate package locks and a Python dependency lock exist. | The repo uses npm and separate app directories. The requested Turborepo/pnpm structure, WXT, Supabase services, SQLAlchemy/Alembic, Dexie and several frontend and test libraries are absent from the application manifests. |
| 7–10 · Onboarding, candidate facts and storage | Resume text import, user verification, profile versions, preferences, local persistence and encrypted profile transfer work. | The guided readiness flow, structured education/employment/project histories, field-level evidence and comprehensive supporting-document records are incomplete. |
| 11–12 · Extension and synchronization | Native Messaging pairs Chrome to one local worker. The side panel reads job status. The paired web view edits the local profile with version checks. | The hosted account, cross-device encrypted sync, offline merge, options page, content-script workflow and extension notifications are missing. |
| 13–15 · Gemini, orchestration and tools | The SDK discovers models and makes a validated function call for job analysis. Usage and state are persisted. | A deterministic Python workflow drives browser steps. The brief’s observation-driven tool-selection loop, broad tool registry, multimodal reasoning, privacy modes, fallback and cost controls are incomplete. |
| 16–18 · Browser, Windows and eligibility | Playwright reads the fixture and assists with known Greenhouse fields. Matching compares required skills with verified facts. Desktop supports native dialogs and an emergency shortcut. | General form interpretation, scoped OS-control fallback and eligibility decisions from work authorization, location and other constraints are missing. |
| 19–20 · Documents | Verified fact IDs determine resume content. Local PDF generation covers resumes and role-specific cover letters. | Full Resume Studio, template/version editing and optional OCR are incomplete. ATS acceptance across employer parsers remains unverified. |
| 21–26 · Accounts, email, forms and adapters | Fixture tests cover account creation, ordinary activation, reuse, screening-answer reuse, upload and receipt capture. The live Greenhouse assistant fills confirmed contact fields and can attach a generated resume. | No production account lifecycle, Gmail activation, general multi-page form engine, or application adapters for Lever, Ashby and the other named ATSs. Hosted generic posting import provides reading and tracking. |
| 27–30 · State, authorization and verification | SQLite records transitions. Review approval precedes fixture submission. Interrupted submission becomes uncertain and cannot be blindly replayed. | The four selectable modes, domain and volume permissions, final form snapshots, live validation, receipt reconciliation and email matching are incomplete. |
| 31–34 · Interface and intervention | The desktop exposes profile, dashboard, Live Agent, tracker, settings and review controls. Recent fixture frames and events are displayed. | Full intervention center, challenge takeover/resume, redacted replay and comparable hosted controls are incomplete. |
| 35–38 · Queue, tracking, notifications and advanced features | Normalized URLs are unique. The worker processes one run at a time. Outcomes, usage, skills and interviews use persisted data. Desktop notifications are opt-in. | Deadline-based prioritization, semantic duplicates across URLs, closed-app delivery, discovery, fraud detection, page-level digital twins, recruiter replies and the full privacy dashboard remain open. |
| 39–40 · Schema and API | SQLite stores jobs, versioned profiles, events, usage, screening answers and outcomes. FastAPI serves jobs, profile, pairing, local integration and document operations. | Cloud tenants, devices, sync, remote tasks, a durable notification service, the full requested schema and realtime WebSocket delivery are absent. |
| 41–44 · Security, recovery and cost | Loopback authentication, scoped Chrome commands, replay checks, credential storage, validated model output, conservative retry behavior and recorded token usage are implemented. | Sanitized processing, cloud isolation, checkpoint-level browser reconstruction, model budgets and load/cost acceptance evidence are missing. Security checks below cover specific controls only. |
| 45–49 · Hosting, configuration and builds | The web app uses a Node job-import API and has Vercel configuration. PowerShell scripts, Electron Builder, PyInstaller, NSIS and Windows CI produce artifacts. | Static Cloudflare Pages needs a separate runtime for job import. Supabase migrations/RLS, a VPS worker with Docker Compose, associated configuration and cloud CI are absent. Clean-machine installation remains unverified. |
| 50–52 · Testing | The controlled recruitment portal supports real browser and PDF tests. The suite passed locally. | The scenario table below identifies the missing live, remote, privacy and clean-install evidence. |
| 53–55 · Roadmap, docs and delivery | README, architecture, security, privacy, scripts and previous verification notes exist. Both release artifacts are present locally. | Several requested standalone documents are absent, including the threat model, cloud-worker setup, Supabase setup and database reference. The remaining production gates prevent final acceptance. |
| 56–57 · References and execution | The architecture notes link to official SDK and platform references. The project builds and runs locally. | This review did not independently recertify third-party licensing, regional data terms, free-tier conditions or every dependency’s compatibility. |

## Mandatory acceptance scenarios

| Scenario | Result | Evidence and outstanding gate |
| --- | --- | --- |
| A · Complete application | Fixture only | Chromium submits synthetic data, uploads a generated PDF and verifies a fixture receipt. Live submission, confirmation email and the full onboarding-to-notification sequence remain open. |
| B · Account reuse | Fixture only | A second fixture application reuses an account. A real supported employer account lifecycle remains unverified. |
| C · Missing information | Partial | A fixture question blocks progress and can reuse a saved answer after opt-in. Submission returns to review. General missing-field detection and automatic continuation remain open. |
| D · Crash recovery | Partial | Startup converts interrupted preparation to paused and interrupted submission to uncertain. Preparation restarts. Browser-state reconstruction at a mid-form checkpoint is missing. |
| E · Authentication challenge | Gap | A user can continue in Edge. Automatic challenge detection, durable pause and verified resumption were not found. |
| F · Duplicate prevention | Tested for supported normalized URLs | A duplicate URL rejects the batch. A second submission of the same confirmed job is rejected. Employer duplicates across different URLs remain open. |
| G · Submission uncertainty | Partial | A lost result becomes uncertain and repeat submission is blocked. Automatic reconciliation with portal or email evidence is missing. |
| H · Chrome extension | Partial | Local pairing, start, polling, shared receipt visibility and revocation are covered. A final Chrome notification is missing. |
| I · Remote web app | Gap | The same-machine paired companion works. The hosted site has no remote worker dispatch. |
| J · Synchronization | Partial locally | Concurrent edits to the shared local profile use version checks. Cross-device sync, offline changes and conflict reconciliation are missing. |
| K · Offline worker | Gap | The PWA reconnect page handles an offline browser. A durable remote queue for an offline desktop worker is missing. |
| L · Security | Partial | The suite checks authorization, restricted actions, bounded model output and replay rejection. The malicious-posting test uses a substituted model response. End-to-end adversarial model behavior remains unverified. |
| M · Gemini privacy | Gap | The analysis payload includes profile facts. No sanitized-mode test establishes that private values stay local. |
| N · Windows installation | Partial | The existing unsigned installer was built previously. The unpacked app and frozen host passed prior smoke tests. Clean install, upgrade and uninstall on the supported Windows versions remain unverified. |

The tests and production implementations used for these distinctions are available in the [workflow suite](../backend/tests/test_workflow.py), [Greenhouse browser test](../backend/tests/test_greenhouse_assist.py), [opt-in integration tests](../backend/tests/test_live.py), [Chrome worker](../chrome-extension/worker.js) and [Windows workflow](../.github/workflows/windows.yml).

## Section 55 deliverables

| Deliverable numbers | Disposition |
| --- | --- |
| 1–5 | Monorepo, Windows app, responsive web app, Chrome extension and local Python runtime exist. Hosted-to-worker execution and production autonomy remain partial. |
| 6–10 | Gemini integration and Playwright are implemented. The profile and local persistence cover a subset of the required fields and protections. Optional encrypted cross-device synchronization is absent. |
| 11–15 | Cloud multi-user isolation is absent. Career accounts are fixture-only. Gmail OAuth is implemented with live verification outstanding. Generated resume and cover-letter PDFs are covered by tests. |
| 16–20 | Dynamic form filling, upload, authorized submission and verification are fixture-tested. Greenhouse has limited live assistance. Confirmation email tracking lacks per-application correlation. |
| 21–25 | Local history, selected notifications, the Live Agent workspace, dialogs and screening-answer memory are implemented to varying degrees. Cloud delivery, comprehensive takeover and general form memory remain open. |
| 26–30 | Recovery, a serial queue and URL deduplication are implemented with the limits above. A test suite and controlled recruitment portal exist. Full acceptance coverage remains open. |
| 31–35 | An unsigned Windows installer and extension ZIP exist locally. The web production build is supported. Supabase migrations and Cloudflare deployment configuration are missing. |
| 36–39 | Docker cloud-worker deployment is missing. Windows GitHub Actions and setup scripts exist. Documentation covers the local release and omits several requested cloud and operational guides. |

## Verification for this audit

- Backend suite on Windows passed 21 tests. Three opt-in checks skipped live Greenhouse reading, Gemini inference and Gmail access.
- Both local production frontends built successfully. Root lint exited successfully with three React warnings in the web app.
- Chrome rendered the supplied logo at a 360-pixel dark viewport and a 1440-pixel light viewport, and decoded the hosted favicon. The paired desktop web view rendered its sidebar logo and favicon. Chrome also verified the PWA manifest, icon URLs, offline fallback and reconnection.
- The existing installer and extension ZIP predate this branding update. Their presence provides artifact inventory, not a fresh clean-machine installation result.
