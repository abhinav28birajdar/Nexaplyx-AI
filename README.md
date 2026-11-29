<div align="center">

# ⚡ NEXAPLYX AI

### Prepare smarter. Apply with confidence.

AI-powered job application preparation, resume generation and tracking for Windows and the web.

![Windows](https://img.shields.io/badge/Windows-x64-0078D4?style=for-the-badge&logo=windows)
![Gemini](https://img.shields.io/badge/Google-Gemini-886FBF?style=for-the-badge&logo=googlegemini&logoColor=white)
![Local First](https://img.shields.io/badge/Local-First-16A34A?style=for-the-badge)

[Features](#-features) · [Tech Stack](#-tech-stack) · [Getting Started](#-getting-started) · [Deployment](#-web-deployment)

</div>

## 🚀 Features

- **AI Job Analysis** — Analyze hosted Greenhouse job postings using Gemini.
- **Resume Generator** — Create single-column PDFs from verified candidate facts.
- **Smart Form Filling** — Fill supported contact fields and attach resumes in Microsoft Edge.
- **Candidate Workspace** — Import resumes, manage profiles and track applications.
- **Gmail Integration** — View recent matching email headers through optional, read-only OAuth access.
- **Web Companion** — Access the local workspace in Chrome, with a separate standalone web app for browser-based tracking.
- **Local-First Storage** — Store desktop profiles, resumes and application data locally.

> Live applications require user review and submission. Automated account registration and submission are tested in a development-only recruitment portal.

## 🛠 Tech Stack

<div align="center">

<img src="https://skillicons.dev/icons?i=python,nodejs,electron,nextjs,react,npm,vercel,github,powershell&perline=9" alt="Python, Node.js, Electron, Next.js, React, npm, Vercel, GitHub, PowerShell" />

![Gemini API](https://img.shields.io/badge/Gemini-API-886FBF?logo=googlegemini&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-Automation-2EAD33?logo=playwright&logoColor=white)
![Gmail API](https://img.shields.io/badge/Gmail-API-EA4335?logo=gmail&logoColor=white)
![PyInstaller](https://img.shields.io/badge/PyInstaller-Packaging-3776AB?logo=python&logoColor=white)

</div>

## ⚙️ Getting Started

1. Install `release/NexaplyxAI-Setup.exe` when available (development builds are unsigned).
2. Configure your Gemini API key and select a model in Settings.
3. Import or create and verify your candidate profile.
4. Paste a hosted Greenhouse job URL and click **Start Agent**.
5. Review the generated resume, fill supported fields in Edge and submit manually.

## 💻 Development

**Requirements:** Windows x64, Python 3.12, Node.js 26 and PowerShell.

```powershell
pwsh -File scripts/setup.ps1
pwsh -File scripts/doctor.ps1
pwsh -File scripts/dev.ps1
pwsh -File scripts/test.ps1
pwsh -File scripts/package.ps1
```

### Local workflow checks

Use `/jobs/101` to exercise the required notice-period question. The job pauses in Live Agent until you enter an answer. Select the reuse checkbox and try `/jobs/102` with the same verified profile version to see the saved answer in review. Both jobs require separate submission approval.

Open the generated cover letter from Live Agent after preparation. Fixture job `/jobs/104` requires both PDFs and uploads them after you approve submission. For hosted Greenhouse jobs, open the cover letter in Live Agent and attach it yourself if the employer requests it.

Live Agent shows estimated skill coverage after preparing a job. Each required skill is checked for a whole-term mention in the verified profile version used for that job. Review the quoted context and the separate required and preferred qualifications before applying.

Open **Analytics** to see application counts, recorded responses, employer and role breakdowns, generated documents, and Gemini usage from the local database. Open a prepared or submitted job in **Live Agent** to record a submission, shortlist, interview, offer, or rejection. Recording an outcome keeps the portal receipt and agent workflow state intact.

Open **Interview Prep** after a verified submission or after recording an application outcome. Choose the job to see practice questions, study topics, and a checklist based on the saved analysis and the verified profile version used for that application.

To move a profile between computers, open **Candidate Profile** and choose **Export encrypted profile**. Enter a passphrase of at least 12 characters and save the `.nxprofile` file. On the destination computer, use **Import encrypted profile** with the same passphrase. Review the fields in the editor, verify them, and save. The export includes the saved name, email, profile facts, and preferences.

See [architecture, security and compatibility](docs/architecture.md) for implementation boundaries and verification.

See the [privacy notice](PRIVACY.md) for stored data and external processing and [security policy](SECURITY.md) for reporting a vulnerability.

Opt-in read-only integration checks use `NEXAPLYX_LIVE_GREENHOUSE_URL`, `NEXAPLYX_LIVE_GEMINI=1`, and `NEXAPLYX_LIVE_GMAIL=1`. Gemini and Gmail checks use credentials already configured in the app. The Gemini test makes a real inference request.

Run `python scripts/smoke_web.py` after building the frontend to verify the Chrome companion using synthetic data. This smoke test requires Google Chrome installed locally.

## ☁️ Web Deployment

Deploy the repository to **Vercel** using `web-app` as the root directory and the **Next.js** framework preset. No environment variables are required for the hosted app.

```bash
npm --prefix web-app ci
npm --prefix web-app run dev
npm --prefix web-app run build
```

The hosted app uses browser storage; Gemini, Gmail and managed-browser workflows remain in the desktop app. The local paired web companion requires the desktop app to remain running.

Chromium-based browsers can install the hosted workspace from the browser menu. Launching it offline displays a reconnect page. The job lookup API and the workspace require a connection.

To verify the PWA locally, run `npm --prefix web-app run start` after building, then run `python scripts/smoke_pwa.py http://localhost:3000/` with Chrome and Python Playwright installed.

## Chrome extension and shared local agent

1. Install the current Windows build and open NEXAPLYX AI. The installer registers the matching Chrome Native Messaging host for the current Windows user.
2. Extract `release/NexaplyxAI-Chrome.zip`. Open `chrome://extensions`, enable Developer mode, select **Load unpacked**, and choose the folder containing `manifest.json`.
3. In desktop **Settings → Chrome extension**, select **Copy Chrome pairing code**. Paste the two-minute code into the extension and select **Pair Chrome**.
4. Open a supported public job in Chrome and click the extension, or paste a job URL in the extension. Select **Apply with NEXAPLYX** to start the same local workflow the desktop uses. Use **Open dashboard** for resume files and decisions, or **Open side panel** to monitor progress.
5. For live hosted Greenhouse jobs, use the dashboard to open the assisted Edge form, confirm the fields, and review and submit the application yourself. In the separate recruitment fixture, the local web dashboard can approve a synthetic submission and Chrome shows its verified receipt.

Run `pwsh -File scripts/build-extension.ps1` to package the Chrome ZIP. For source-only development, `pwsh -File scripts/register_chrome.ps1` registers the locally built host if there is no conflicting installation. Use **Revoke Chrome sessions** to disconnect all paired Chrome sessions. Pair again after restarting Chrome or the local backend.

The public hosted app supports tracking and importing public posting details. Use **Open dashboard** from the extension or **Open web app** from the desktop for the workspace that shares your local data.

The Chrome extension uses Manifest V3, Chrome Native Messaging, and the local agent. It reads only the current tab URL upon an explicit extension invocation. It never receives the full candidate profile or credentials.

## 🔒 Privacy & Documentation

Desktop data is stored under `%LOCALAPPDATA%\NexaplyxAI`. Selected profile facts are sent to Gemini for analysis; API usage may be billable. Gmail access is optional and read-only.

See [Architecture, Security & Compatibility](docs/architecture.md) for implementation and testing details.

---

<div align="center">

**⚡ NEXAPLYX AI — Your next opportunity, intelligently prepared.**

</div>
