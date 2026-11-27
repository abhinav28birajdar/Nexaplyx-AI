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

## ☁️ Web Deployment

Deploy the repository to **Vercel** using `web-app` as the root directory and the **Next.js** framework preset. No environment variables are required for the hosted app.

```bash
npm --prefix web-app ci
npm --prefix web-app run dev
npm --prefix web-app run build
```

The hosted app uses browser storage; Gemini, Gmail and managed-browser workflows remain in the desktop app. The local paired web companion requires the desktop app to remain running.

## 🔒 Privacy & Documentation

Desktop data is stored under `%LOCALAPPDATA%\NexaplyxAI`. Selected profile facts are sent to Gemini for analysis; API usage may be billable. Gmail access is optional and read-only.

See [Architecture, Security & Compatibility](docs/architecture.md) for implementation and testing details.

---

<div align="center">

**⚡ NEXAPLYX AI — Your next opportunity, intelligently prepared.**

</div>
