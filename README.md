# NEXAPLYX AI

NEXAPLYX AI is a Windows desktop app for preparing and tracking job applications. It reads hosted Greenhouse postings, calls Gemini for job analysis, and generates a single-column PDF from a verified profile. For supported hosted Greenhouse forms, the app can fill contact details in a separate Microsoft Edge window and hand the application back to the user. The development-only recruitment portal exercises Playwright account registration, simulated activation, account reuse, form filling, PDF upload, explicit approval, submission, and receipt capture.

## Run on Windows

Install `release/NexaplyxAI-Setup.exe` when a build is available, then open NEXAPLYX AI from the Start menu. The app launches its own Python backend. The development installer is unsigned. Windows may show an unknown-publisher warning.

1. Open Settings and configure a Gemini key in the desktop credential dialog. The app discovers compatible text-generation models and lets you choose one. A billable Google project may charge for requests according to its own billing settings.
2. Open Candidate Profile. Enter your name and email. Add facts directly or import a PDF, DOCX, or TXT resume, then remove any lines you do not want sent to Gemini. Verify and save the profile.
3. Paste one hosted Greenhouse URL per line on the Dashboard and select **Start Agent**.
4. Open the generated PDF in the application workspace. With Microsoft Edge installed, use **Fill contact details in Edge** and confirm your first and last name. The agent fills those names and the verified email used for the application. Select the option to attach the generated resume if the posting uses a supported resume field. Check the attachment, answer the remaining questions, and submit in Edge. **Open Greenhouse posting** opens the job in your default browser if you prefer to complete every field yourself.
5. Optionally enable the Gmail API in a Google Cloud project, configure its consent screen, add your account as a test user when required, and download a **Desktop app** OAuth client JSON. Choose that file from Email Center and authorize access in your browser. The app displays headers from recent matching messages. Disconnect removes the local credential. To revoke Google's grant, remove the app's access from your Google Account.

## Use the web companion in Chrome

Set Chrome as your default browser if you want the desktop to launch it. Select **Open web app** in the desktop header. A one-time pairing link opens the same NEXAPLYX workspace on this computer. Keep the desktop running while using the web companion. Profile edits, resume imports, and queued jobs use the same local database in both views. Chrome keeps a temporary pairing session. Resume and profile contents stay in the local application data folder.

The web companion supports choosing the Gmail Desktop OAuth file and starting the browser consent flow. The OAuth flow requires consent from the Gmail account owner. To receive job-state notifications, choose **Enable application alerts** in Settings and keep that view or the desktop running. Gmail Inbox remains a read-only, on-demand connection.

This release is local, single-user software. It needs no app hosting subscription. Gemini's free quota depends on the Google project and available models. Public multi-user accounts, cloud synchronization, and notifications while the app is closed are outside this release.

## Develop and package

Use Windows x64, Python 3.12, and Node 26.

```powershell
pwsh -File scripts/setup.ps1
pwsh -File scripts/doctor.ps1
pwsh -File scripts/dev.ps1
pwsh -File scripts/test.ps1
pwsh -File scripts/package.ps1
```

The setup script installs pinned Python and npm dependencies and downloads the matching headless Chromium runtime. Packaging freezes Python with PyInstaller and bundles it and Chromium using Electron Builder and NSIS. The unsigned build disables executable signing and resource editing. For distribution, enable resource editing and configure Authenticode signing in Electron Builder. Install data lives under `%LOCALAPPDATA%\NexaplyxAI`, outside the install directory.

### Local recruitment fixture

In one PowerShell session, start `python -m uvicorn backend.tests.portal:app --host 127.0.0.1 --port 8765` from the project. Use the setup virtual environment or the Python interpreter with the project dependencies. In a second session:

```powershell
$env:NEXAPLYX_TEST_PORTAL = 'http://127.0.0.1:8765'
$env:NEXAPLYX_DATA = Join-Path (Get-Location) 'build/demo-data'
pwsh -File scripts/dev.ps1
```

Use a synthetic profile and paste `http://127.0.0.1:8765/jobs/1`. Approve after reviewing the generated PDF. The fixture creates a synthetic candidate account, confirms its activation through the fixture outbox, and reuses the account on a second job. The packaged app ignores the fixture override. Automated tests start a separate fixture with an ephemeral localhost port and substitute a Gemini result inside the test process.

See [architecture, security and compatibility](docs/architecture.md) for implementation boundaries and verification.

Opt-in read-only integration checks use `NEXAPLYX_LIVE_GREENHOUSE_URL`, `NEXAPLYX_LIVE_GEMINI=1`, and `NEXAPLYX_LIVE_GMAIL=1`. Gemini and Gmail checks use credentials already configured in the app. The Gemini test makes a real inference request.

Run `python scripts/smoke_web.py` after building the frontend to verify the Chrome companion using synthetic data. This smoke test requires Google Chrome installed locally.

## Deploy the web app on Vercel

Import this GitHub repository into Vercel and set the **Root Directory** to `web-app`. Select the **Next.js** framework preset. Leave build and output settings at their defaults. This project contains the site and its public job lookup route in one Next.js deployment. It requires no environment variables.

Run `npm --prefix web-app ci` and `npm --prefix web-app run build` to check the hosted project locally. Use `npm --prefix web-app run dev` for development.

The hosted app saves profiles and application statuses in the current browser. It imports public job pages from different sites and saves links when details require sign-in, JavaScript, or disallow automated reads. It also supports a printable resume and opens the original employer application. The Windows app continues to provide the local Gemini, Gmail, and managed-browser workflows.
