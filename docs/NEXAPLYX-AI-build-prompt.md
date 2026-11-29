# NEXAPLYX AI — Autonomous Career Intelligence and Job Application Platform

**Tagline:** One Link. Total Automation.

## 1. Role and responsibilities

Act as a Principal Software Architect, Senior Agentic AI Engineer, Full Stack Developer, Windows Desktop Application Developer, Chrome Extension Developer, Browser Automation Engineer, Cloud Engineer, Cybersecurity Engineer, Database Architect, UI/UX Designer and QA Engineer.

Your responsibility is to build a complete, secure, scalable, production-ready AI-powered job application platform named **NEXAPLYX AI**.

Build three interconnected applications:

1. NEXAPLYX AI Desktop — Windows desktop application.
2. NEXAPLYX AI Web — responsive web application and installable PWA.
3. NEXAPLYX AI Chrome — Chrome browser extension.

All three applications must communicate with a shared autonomous AI agent engine.

You must directly implement source code, install dependencies, configure services, execute development commands, debug errors, test functionality and generate deployment-ready builds.

Do not simply explain how the application could be built.

Build the actual working product.

## 2. Main product objective

Create a genuinely autonomous AI agent that allows users to complete supported job applications by simply pasting a job posting or career portal URL.

The user should complete a one-time setup:

1. Create a NEXAPLYX AI profile.
2. Configure their Gemini API key.
3. Upload their existing resume.
4. Verify extracted candidate information.
5. Complete any missing profile information.
6. Connect their email account.
7. Configure job preferences.
8. Configure automation permissions.
9. Optionally connect the desktop, web and Chrome extension.
10. Complete onboarding.

After onboarding, the normal workflow must be:

Paste Job URL → Start Agent → Analyze Job → Generate Resume → Open Portal → Authenticate → Complete Application → Upload Documents → Validate → Submit → Verify → Notify.

The agent should complete all supported and authorized steps without unnecessary user intervention.

The application must not require users to repeatedly enter the same information.

## 3. Non-negotiable requirements

- Build a real autonomous AI agent, not a chatbot.
- Use actual Gemini API function calling.
- Implement real browser automation.
- Implement real resume generation.
- Implement real account management.
- Implement real email integration.
- Implement real application submission.
- Implement real submission verification.
- Build functional desktop, web and Chrome applications.
- Persist user information permanently.
- Synchronize approved information between platforms.
- Use free and open-source technologies wherever practical.
- Support bring-your-own Gemini API key.
- Do not require unnecessary paid services.
- Never fabricate candidate information.
- Never use fake production success messages.
- Never leave essential features as placeholders.
- Never bypass website security or anti-automation restrictions.
- Never silently expose private user information.
- Never claim that an untested integration is operational.

Prioritize a complete working vertical workflow before adding optional features.

## 4. Application branding and UI direction

Product name: NEXAPLYX AI
Product category: Autonomous Career Intelligence Platform
Tagline: One Link. Total Automation.

### Visual direction

Use [rh.design](https://www.rh.design/) and its [navigation on Navbar Gallery](https://www.navbar.gallery/navbar/rh-design) as inspiration for large editorial typography, generous spacing, a compact navigation bar, grouped product navigation, and polished interactive previews. Give NEXAPLYX AI its own layout, typography, copy, graphics, and identity. Use the expressive styling on the public site. Keep the desktop dashboard, web workspace, and Chrome side panel focused on their everyday tasks.

Use **Rose 600 (`#E11D48`)** as the primary accent for filled buttons, key highlights, and selected controls. Use Rose 700 (`#BE123C`) for filled-button hover and pressed treatments, with white button text. Use neutral backgrounds and borders, zinc-based text and surfaces, and distinct semantic colors for success, warning, and errors. Use a contrast-checked rose text and focus treatment on each surface. Convey status through text or icons as well as color.

Support Light, Dark, and System settings. Default to the operating system preference, persist explicit choices locally, apply the theme before first paint where possible, and respond to system changes in System mode. Theme forms, dialogs, dropdowns, previews, charts, and error states across all three clients.

### Responsive public site

Build a responsive header with the NEXAPLYX AI brand, product navigation, theme control, a visible [GitHub repository link](https://github.com/abhinav28birajdar/Nexaplyx-AI), and a primary workspace action. Group existing features under a keyboard-accessible Product menu on wide screens and use a single-column disclosure menu on mobile.

Lead with a large two-line headline, a short benefit statement, a rose primary CTA, and an interactive demo for posting import, candidate profile, and progress tracking. Follow with Web, Windows, and Chrome entry points and concise setup information. Label illustrative previews as demos. Link the hosted tracker directly and provide inline Windows and Chrome setup guidance where a published download is unavailable.

Describe the hosted web workflow as public posting import, browser-local tracking and candidate profiles, and resume printing. Describe Gemini job analysis and assisted application workflows under Windows. Keep documented platform goals separate from the capabilities verified in the current release.

Provide clear loading, empty, offline, approval, error, and success states in the workspace. Check narrow mobile widths, wide desktop layouts, and Chrome side-panel widths. Support keyboard navigation, visible focus, and accessible names for icon-only controls.

### GSAP, Framer Motion, and hover behavior

Use GSAP for scoped headline and section-heading text reveals. Preserve readable text before hydration, clean up timelines on unmount, and keep the text accessible. Use Framer Motion for component and layout transitions, menu panels, and card feedback in React interfaces. Give each animation one owner and use transforms and opacity for short, smooth transitions.

Vary feedback by control. Lift primary buttons subtly, shift arrow icons, underline navigation links, and change card borders or elevate slightly. Keep all essential interactions available on touch. Respect reduced-motion preferences in GSAP, Framer Motion, and CSS by showing content immediately and using static interaction feedback.

### Footer and author links

Use the credit **Built by Abhinav** and link it to [Abhinav’s portfolio](https://abhinav28birajdar.vercel.app/). Include the [GitHub repository](https://github.com/abhinav28birajdar/Nexaplyx-AI) again at the bottom. Include the public profiles listed on [Abhinav’s GitHub profile](https://github.com/abhinav28birajdar).

- [GitHub profile](https://github.com/abhinav28birajdar)
- [LinkedIn](https://www.linkedin.com/in/abhinav28birajdar/)
- [X](https://x.com/abhi28birajdar)
- [Instagram](https://www.instagram.com/abhinav28birajdar/)
- [Bluesky](https://bsky.app/profile/abhinav28birajdar.bsky.social)

Keep footer destinations in one shared configuration where practical. Use descriptive labels and link privacy, documentation, and download pages when their destinations are available.


## 5. Complete technology stack

### Desktop application

- Electron.js
- React
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui
- Lucide React
- Framer Motion
- GSAP for scoped text animations
- Zustand
- TanStack Query
- Electron Builder
- NSIS

### Web application

- Next.js
- React
- TypeScript
- Tailwind CSS
- shadcn/ui
- GSAP for text reveals
- Framer Motion for React component transitions
- Progressive Web App
- Service Worker
- IndexedDB
- Dexie.js
- Web Crypto API

Use a static-export-compatible Next.js architecture for low-cost static hosting. Do not depend on server actions or server-side rendering unless a compatible deployment runtime is explicitly configured.

### Chrome extension

- WXT
- Manifest V3
- React
- TypeScript
- Tailwind CSS
- Chrome Extension APIs
- Chrome Native Messaging
- Chrome Side Panel API
- Chrome Storage API
- Chrome Notifications API

### Backend and AI agent

- Python
- FastAPI
- Uvicorn
- Asyncio
- Pydantic
- SQLAlchemy
- Alembic
- WebSockets
- Google GenAI SDK
- Gemini API
- LangGraph
- APScheduler
- HTTPX

### Browser automation

- Playwright
- Chromium
- Chrome DevTools Protocol
- DOM inspection
- Accessibility tree inspection
- Gemini multimodal screenshot interpretation
- Optional Browser Use integration

### Desktop interaction

- PyAutoGUI
- pywinauto
- Pillow
- Windows native APIs

### Storage and synchronization

- SQLite
- SQLCipher or reviewed application-level field encryption
- IndexedDB
- Supabase PostgreSQL
- Supabase Storage
- Supabase Realtime
- Supabase Auth

### Documents

- PyMuPDF
- python-docx
- ReportLab
- Jinja2
- Pillow
- Optional local Tesseract OCR

### Security

- OAuth 2.0
- PKCE
- TLS
- AES-256-GCM
- Argon2id where password-based key derivation is needed
- Windows DPAPI
- Windows Credential Manager
- Python cryptography library
- Web Crypto API

### Testing and deployment

- Pytest
- Vitest
- Playwright Test
- Ruff
- ESLint
- Prettier
- GitHub Actions
- Docker
- Docker Compose
- Cloudflare Pages
- Supabase
- PyInstaller
- Electron Builder

Verify compatible stable versions using official documentation. Generate dependency lockfiles.

## 6. System architecture

Implement a modular local-first architecture with four principal layers.

### Presentation layer

- Desktop application
- Web application
- Chrome extension

### Local execution layer

- FastAPI local backend
- Autonomous agent orchestrator
- Browser automation engine
- Document generation engine
- Account manager
- Email integration
- Secure credential manager
- Local SQLite database
- Background worker

### Optional cloud coordination layer

- User authentication
- Encrypted synchronization
- Device registration
- Remote task queue
- Application status events
- Notification delivery
- Encrypted document storage

### External integrations

- Google Gemini API
- Gmail API
- Permitted career portals
- Authorized job sources

The local execution layer must remain the primary automation engine.

Do not require three separate AI agent implementations. Build one shared engine that can receive commands from all authorized clients.

## 7. Execution modes

Implement three deployment modes.

### Local-first mode

- No cloud account required.
- Desktop application and extension communicate with the local agent.
- Candidate data remains on the user's computer.
- Web interface can be served locally.
- Gemini requests require internet connectivity.
- Lowest operating cost.

### Hybrid synchronized mode

- Desktop, web and Chrome extension share approved encrypted data.
- The local computer executes browser automation.
- The web application can remotely queue jobs.
- Cloud services coordinate encrypted synchronization and task delivery.
- The desktop worker must be online to execute remote tasks.

### Optional hosted-worker mode

- Deploy an isolated Python and Playwright worker on a user-controlled server.
- Support authorized remote browser execution.
- Isolate users and browser sessions.
- Require explicit configuration and consent.
- Do not claim that continuous hosted browser execution is available for free.

Implement local-first and hybrid modes completely. Provide an optional self-hosted worker deployment using Docker.

Never mark a queued job as running when no execution worker is available.

## 8. Monorepo architecture

Create a maintainable monorepo using pnpm workspaces and Turborepo where appropriate.

Repository structure:

- apps/desktop
- apps/web
- apps/chrome-extension
- services/agent-runtime
- services/native-messaging-host
- services/sync-gateway
- services/test-recruitment-portal
- packages/ui
- packages/types
- packages/api-client
- packages/config
- packages/validation
- packages/crypto
- packages/event-contracts
- packages/design-system
- infrastructure/supabase
- infrastructure/docker
- infrastructure/cloudflare
- scripts
- tests
- docs
- assets
- .github/workflows

Inside the Python agent runtime, create:

- api
- agents
- orchestrator
- workflows
- tools
- browser
- browser/adapters
- desktop
- llm
- memory
- email
- authentication
- documents
- security
- database
- models
- schemas
- synchronization
- notifications
- scheduler
- services
- tests

Share TypeScript types, API clients, validation schemas and UI components across all frontend applications.

Generate frontend API types from the backend OpenAPI contract.

## 9. Desktop application

Build a fully installable Windows desktop application for Windows 10 and Windows 11 x64.

The desktop application must:

- Start the Python backend automatically.
- Launch the required browser runtime automatically.
- Initialize the local database.
- Restore previously saved settings.
- Restore interrupted workflows safely.
- Display live agent activity.
- Work without requiring the user to open a terminal.
- Support an optional system tray background worker.
- Display native Windows notifications.
- Provide emergency stop controls.

Create these pages:

- Dashboard
- New Application
- Live Agent Workspace
- Job Discovery
- Job Queue
- Candidate Profile
- Resume Studio
- Cover Letter Studio
- Document Manager
- Career Account Manager
- Email Center
- Application Tracker
- Calendar and Interviews
- Notification Center
- Approval Center
- Analytics
- Connected Devices
- Synchronization
- Agent Logs
- Settings
- Security and Privacy
- Help and Diagnostics

Every essential button and page must have actual functionality.

## 10. Web application

Build a responsive, installable web application.

The web application must support:

- Secure account authentication.
- Local-worker pairing.
- Candidate profile management.
- Resume importing and management.
- Job URL submission.
- Remote job queue management.
- Real-time application progress.
- Application history.
- Document preview.
- Approval requests.
- Missing-information requests.
- Notifications.
- Recruitment analytics.
- Connected device management.
- Synchronization settings.

Users should be able to paste a job URL from their phone or another computer and send it to their authorized desktop worker.

When the worker is offline:

- Display its offline status.
- Save the job in the queue.
- Execute only after the worker reconnects.
- Do not generate fake progress.

Use IndexedDB for approved offline data caching.

Provide an installable PWA with a service worker, application manifest and offline UI support.

Do not cache sensitive API responses or decrypted personal documents through an unrestricted service worker cache.

## 11. Chrome extension

Build a complete Manifest V3 Chrome extension.

The extension must support:

- One-click job URL capture.
- Sending the current job to NEXAPLYX AI.
- Job description extraction from the active authorized tab.
- Job bookmarking.
- Duplicate application detection.
- Application status indicators.
- Candidate profile connection.
- Resume selection.
- Assisted form filling.
- Side panel displaying agent progress.
- Desktop agent connection.
- Native notifications.
- Manual takeover.
- Approval requests.

Create:

- Extension popup.
- Side panel.
- Options page.
- Background service worker.
- Content scripts.
- Native Messaging client.
- Connection manager.

Use minimal browser permissions.

Request access to individual job portal origins when necessary.

Use activeTab and optional host permissions rather than blanket access to all websites.

Do not collect general browsing history, browser passwords, unrelated cookies or personal website data.

Do not execute remotely supplied JavaScript or arbitrary AI-generated scripts.

Keep extension behavior within the packaged and reviewable extension code.

Use Chrome Native Messaging for communication with the local desktop agent.

The Windows installer must register the Native Messaging host and restrict it to the authorized extension identifier.

Handle extension service worker suspension and reconnection.

The extension should be an application companion, not the sole long-running automation engine.

Use Playwright in the local worker for complex browser automation.

Provide unpacked extension installation instructions and Chrome Web Store packaging instructions.

## 12. One-time onboarding system

Build a guided onboarding wizard.

### Step 1 — Create profile

Allow local-only profile creation or synchronized account creation.

### Step 2 — Connect Gemini

- Enter API key.
- Validate the key.
- Discover compatible models.
- Select preferred model.
- Configure usage limits.
- Explain data processing and pricing.

### Step 3 — Import resume

Support PDF, DOCX, TXT and JSON.

### Step 4 — Extract candidate information

Use local parsing first.

Use Gemini only for information permitted under the selected data-processing mode.

### Step 5 — Verify candidate profile

Display extracted fields and their source information.

Request corrections or confirmation.

### Step 6 — Complete missing information

Display a structured profile completion checklist.

### Step 7 — Connect Gmail

Use the official Google OAuth flow.

### Step 8 — Configure job preferences

Select roles, locations, salary expectations and other requirements.

### Step 9 — Configure automation permissions

Control account creation, data sharing, ordinary email activation, document uploads and application submission.

### Step 10 — Connect devices

Optionally pair web and Chrome applications.

### Step 11 — Test system

Verify browser availability, database access, Gemini connectivity and configured integrations.

### Step 12 — Finish onboarding

Open the dashboard and allow the first application.

Persist onboarding progress and avoid repeating completed steps.

## 13. Complete candidate profile

Create a comprehensive editable candidate profile.

### Personal information

- First name
- Middle name
- Last name
- Full legal name
- Preferred name
- Primary email
- Alternate email
- Phone number
- Country code
- Date of birth, only if provided and needed
- Current address
- Permanent address
- City
- State
- Country
- Postal code
- Nationality, where required
- Preferred contact method

Optional sensitive demographic information must require explicit consent.

### Education

Support unlimited education records.

- Institution name
- Degree
- Specialization
- University
- Academic board
- Start date
- End date
- Graduation year
- CGPA
- CGPA scale
- Percentage
- Academic status
- Backlogs
- Academic gaps
- Gap explanations

Support Class 10, Class 12, diploma, undergraduate and postgraduate records.

### Employment and internships

- Company name
- Job title
- Employment type
- Start date
- End date
- Experience duration
- Responsibilities
- Achievements
- Verified metrics
- Notice period
- Current employment status
- Joining availability

### Technical skills

Support categorized skills:

- Programming languages
- Frontend development
- Backend development
- Full stack development
- Mobile development
- AI engineering
- Machine learning
- Cloud computing
- DevOps
- Databases
- System design
- Testing
- Cybersecurity
- Development tools
- Frameworks
- Libraries

Allow proficiency levels only when supported by user-provided information.

### Projects

Each project should contain:

- Project name
- Description
- Problem solved
- Technologies
- Architecture
- Features
- Individual contributions
- Challenges solved
- Verified achievements
- Verified metrics
- GitHub URL
- Live deployment URL
- Project duration

### Certifications

- Certification name
- Issuer
- Issue date
- Expiration date
- Credential ID
- Credential URL
- Certificate document

### Professional achievements

- Awards
- Hackathons
- Research publications
- Open-source contributions
- Leadership experience
- Volunteer activities

### Professional links

- GitHub
- LinkedIn
- Portfolio
- LeetCode
- Codeforces
- HackerRank
- Other professional profiles

### Job preferences

- Preferred roles
- Preferred locations
- Preferred industries
- Full-time or internship
- Remote, hybrid or onsite
- Expected salary
- Expected stipend
- Minimum acceptable compensation
- Willingness to relocate
- Work authorization
- Visa sponsorship requirements
- Notice period
- Joining availability
- Preferred companies
- Excluded companies

### Supporting documents

- Original resume
- Academic transcripts
- Certificates
- Cover letters
- Portfolio documents
- Other voluntarily provided application documents

Do not collect unnecessary government identifiers, financial information or unrelated private documents.

## 14. Verified candidate fact engine

Implement a structured candidate fact system rather than storing only unstructured resume text.

Every important candidate fact must include:

- Unique fact ID
- Category
- Value
- Source
- Verification status
- Confidence indicator
- Creation date
- Last updated date
- Effective date
- Optional expiration date

Separate facts into:

- User verified
- Document extracted
- AI suggested
- Unverified
- Conflicting
- Outdated

Only verified or explicitly approved information may be submitted.

Maintain profile version history.

Prevent the AI from silently modifying verified facts.

When new information conflicts with stored information, display a verification request.

## 15. Permanent local storage

Store desktop data under:

`%LOCALAPPDATA%\NexaplyxAI\`

Create directories for:

- database
- profiles
- browser-sessions
- resumes/original
- resumes/master
- resumes/generated
- cover-letters
- documents
- evidence
- screenshots
- applications
- backups
- logs
- cache
- configuration
- temporary

Use SQLite as the authoritative local database.

Enable appropriate transactions, migrations, indexes and write-ahead logging.

Encrypt sensitive profile data and protected documents.

Protect encryption keys using operating system credential storage.

Implement:

- Automatic saving
- Database migrations
- Encrypted backup
- Backup restoration
- Data export
- Data import
- Profile versioning
- Data retention policies
- Complete profile deletion
- Secure credential removal

Never store plaintext passwords, Gemini API keys or OAuth refresh tokens in ordinary database tables.

## 16. Cross-platform synchronization

Implement an opt-in, offline-first synchronization engine.

Synchronize approved categories:

- Candidate profile
- Education
- Skills
- Projects
- Certifications
- Job preferences
- Screening answers
- Application history
- Job queue
- Notifications
- Resume metadata
- Selected documents

Do not synchronize by default:

- Career portal passwords
- Browser authentication cookies
- Raw browser session state
- Gemini API keys
- Gmail refresh tokens
- Authentication codes
- Unredacted screenshots
- Unrelated email content

Use encrypted synchronization envelopes.

Each synchronized record must contain:

- Record ID
- User ID
- Device ID
- Record type
- Schema version
- Revision number
- Updated timestamp
- Deletion marker
- Encrypted payload
- Integrity protection

Implement:

- Local change journal
- Outbox pattern
- Incremental synchronization
- Idempotent updates
- Retry queues
- Offline change tracking
- Conflict detection
- Conflict resolution UI
- Deletion synchronization
- Device revocation
- Full resynchronization
- Schema migration

For critical candidate facts, require explicit conflict resolution rather than silently applying last-write-wins.

Encrypt personal payloads before cloud upload.

Use authenticated encryption with unique nonces and reviewed cryptographic libraries.

Implement a versioned key-management scheme, per-device key wrapping, recovery codes and secure device pairing.

Do not invent custom cryptographic algorithms.

Document that encrypted data may become unrecoverable if every authorized device and recovery key is lost.

## 17. Authentication and connected devices

Support local-only usage without an online account.

For synchronized usage, implement:

- Supabase Auth
- Email authentication
- Google sign-in
- OAuth 2.0 with PKCE
- Session expiration
- Session refresh
- Logout
- Optional account recovery
- Device registration
- Device revocation

Create a Connected Devices page.

Display:

- Device name
- Device type
- Platform
- Last active time
- Connection status
- Synchronization status
- Worker availability
- Permission level

Support one-time pairing codes or QR-based pairing with expiration.

Prevent replay attacks.

Require explicit confirmation on an already trusted device when pairing a new device.

Use short-lived scoped credentials.

Never allow a remote account session alone to grant unrestricted computer access.

## 18. Gemini API integration

Configure a replacement Gemini credential through the desktop Settings credential dialog. Use platform-protected storage for saved keys. Rotate credentials shared in chat before configuring the replacement. Keep example values empty and keep real credentials out of prompts, source code, repositories, browser bundles, extension storage, logs, and test fixtures. Run live Gemini acceptance checks only with a separately configured credential.

Use Gemini as the central reasoning engine.

Use the official Google GenAI SDK.

Implement a dedicated GeminiService containing:

- API key validation
- Secure key storage
- Available model discovery
- Model capability detection
- Model selection
- Structured output generation
- Function calling
- Multimodal reasoning
- Request timeouts
- Rate limit handling
- Retry logic
- Usage tracking
- Cost estimation
- Context management
- Response schema validation
- Circuit breakers
- Fallback model configuration

Do not hardcode obsolete model identifiers.

Select an available, cost-efficient Gemini model for routine operations.

Use more capable models only when required and authorized.

Support standard Gemini function calling even if specialized Computer Use models are unavailable.

Implement two AI privacy modes.

### Free-tier privacy mode

- Send only nonpersonal, nonconfidential public job information and sanitized technical context to Gemini.
- Never send raw resumes, names, addresses, contact details, credentials, private emails or identifying screenshots.
- Perform candidate profile extraction, deterministic matching and final field substitution locally.
- Let Gemini generate nonpersonal templates, job analysis and generic form mappings.
- Use local rules or an optional local model for private-data transformations.
- Block model requests if sanitization cannot be guaranteed.

### Authorized paid processing mode

- Require explicit user configuration.
- Check applicable API terms and data-processing requirements.
- Send only the minimum permitted candidate context.
- Continue excluding credentials, authentication codes and unrelated sensitive information.
- Enforce user-defined budgets.

Never assume a free API key permits unrestricted processing of private candidate information.

Do not automatically upgrade billing.

## 19. Autonomous agent architecture

Implement a genuine stateful agent architecture.

Create specialist modules or agents:

1. Master Orchestrator Agent
2. Job Discovery Agent
3. Job URL Analyzer Agent
4. Job Description Agent
5. Eligibility Agent
6. Candidate Memory Agent
7. Skill Matching Agent
8. Resume Generation Agent
9. Cover Letter Agent
10. Browser Navigation Agent
11. Browser Vision Agent
12. Account Registration Agent
13. Authentication Agent
14. Email Activation Agent
15. Form Understanding Agent
16. Form Filling Agent
17. Screening Question Agent
18. Document Upload Agent
19. Application Validation Agent
20. Submission Agent
21. Confirmation Verification Agent
22. Error Recovery Agent
23. Duplicate Detection Agent
24. Recruitment Tracking Agent
25. Notification Agent
26. Security and Permission Agent
27. Cost Optimization Agent

Implement these as specialist modules sharing one runtime and state store.

Do not create unnecessary model calls by making every deterministic operation a separate LLM-powered agent.

Use LangGraph or an equivalent explicit persistent graph.

## 20. Autonomous execution loop

Implement the following cycle:

1. Observe current environment.
2. Identify the current workflow stage.
3. Retrieve relevant verified information.
4. Determine the next objective.
5. Select an allowed tool.
6. Validate tool arguments.
7. Check authorization.
8. Execute the action.
9. Observe the actual result.
10. Verify expected changes.
11. Save workflow state.
12. Continue, replan, recover or request intervention.

Every consequential action must be validated outside the AI model.

The orchestrator must maintain:

- Task ID
- Active job
- Candidate profile version
- Current URL
- Browser session ID
- Current workflow state
- Completed steps
- Pending steps
- Known form fields
- Uploaded documents
- Account state
- Authorization state
- Retry counters
- Tool execution history
- Remaining API budget
- Active blockers
- Submission status

Display concise action summaries in the user interface, not private model reasoning.

## 21. Agent tool registry

Create a typed tool registry.

### Navigation tools

- navigate_browser
- open_tab
- switch_tab
- close_tab
- get_current_url
- get_page_title
- get_page_text
- extract_accessibility_tree
- inspect_form
- capture_screenshot
- wait_for_element

### Browser interaction tools

- click_element
- fill_field
- clear_field
- select_dropdown
- select_radio
- toggle_checkbox
- scroll_page
- handle_popup
- upload_document
- inspect_validation_errors

### Candidate tools

- get_verified_candidate_fact
- get_candidate_profile
- get_job_preferences
- get_education_records
- get_employment_records
- get_candidate_projects
- get_candidate_skills
- find_screening_answer
- request_missing_information
- save_approved_answer

### Job intelligence tools

- extract_job_description
- identify_job_platform
- check_job_eligibility
- calculate_estimated_match
- detect_duplicate_application
- detect_suspicious_job

### Document tools

- import_resume
- extract_resume_locally
- generate_tailored_resume
- generate_cover_letter
- validate_document
- preview_document
- get_approved_document

### Account and email tools

- find_existing_account
- check_browser_session
- create_candidate_account
- login_candidate_account
- request_password_reset
- find_related_activation_email
- validate_activation_link
- open_authorized_activation_link
- request_user_authentication

### Application tools

- validate_application
- request_submission_approval
- submit_application
- verify_submission
- save_application_record
- save_checkpoint

### Workflow control tools

- pause_agent
- resume_agent
- stop_agent
- retry_step
- request_manual_takeover
- notify_user

Every tool must declare:

- Input schema
- Output schema
- Required permission
- Timeout
- Retry behavior
- Side-effect classification
- Allowed workflow states
- Audit requirements

Do not expose arbitrary shell execution, arbitrary code execution or unrestricted filesystem access as AI tools.

## 22. Browser automation engine

Use Playwright as the primary browser execution system.

Implement:

- Isolated persistent Chromium profiles.
- Browser context management.
- Session persistence.
- Multi-tab support.
- Popup handling.
- Redirect handling.
- Dynamic pages.
- SPA navigation.
- Iframes.
- Supported shadow DOM.
- Native and custom dropdowns.
- Date pickers.
- Radio buttons.
- Checkboxes.
- File uploads.
- Multi-step forms.
- Dynamic validation.
- Browser screenshots.
- Accessibility tree extraction.

Use this interaction priority:

1. Tested platform adapter.
2. Semantic DOM locator.
3. Accessible label or role.
4. Contextual field mapping.
5. Sanitized visual interpretation.
6. Manual takeover.

Use screenshot-based reasoning only when necessary.

Do not rely exclusively on hardcoded selectors or screen coordinates.

Reobserve elements after navigation.

Use explicit waits, stable locators, bounded retries and actual result verification.

Use a dedicated managed browser profile rather than accessing the user's everyday browsing session by default.

## 23. Live Agent Workspace

Create a real-time workspace in the desktop and web applications.

### Left panel

- Company
- Job title
- Job ID
- Job location
- Job requirements
- Estimated eligibility
- Estimated match score
- Current stage
- Workflow checklist

### Center panel

- Live browser preview
- Current URL
- Browser tabs
- Back and forward controls
- Refresh
- Selected-element highlighting
- Browser interaction indicators
- Resume preview
- Manual takeover

### Right panel

- Agent action summaries
- Current operation
- Tool results
- Event timeline
- Authentication requests
- Generated documents
- Missing information
- Approval requests
- Error recovery actions

### Controls

- Start
- Pause
- Resume
- Stop
- Retry
- Skip
- Take Control
- Emergency Stop

Stream browser frames from the local worker using WebSockets or an appropriate Chromium screencast.

Keep live frames local by default.

For optional remote preview, require explicit authorization and authenticated encrypted transport.

Redact passwords, verification codes and private fields.

Do not weaken website security to embed external recruitment websites in an iframe.

## 24. Windows desktop control

Implement optional native desktop automation.

Support:

- Authorized window detection.
- Selected-window screenshots.
- Mouse clicks.
- Keyboard input.
- Scrolling.
- Native file chooser interaction.
- Approved application window switching.

Use PyAutoGUI and pywinauto only when browser-native methods are insufficient.

Desktop control must be disabled by default.

Require explicit permission to activate it.

Restrict it to approved windows and directories.

Do not allow unrelated application access, arbitrary OS configuration changes or unrestricted computer commands.

Implement a global emergency stop shortcut.

## 25. Job description intelligence

When the user pastes a job URL:

- Validate the URL.
- Resolve permitted redirects.
- Extract company name.
- Extract job title.
- Extract job ID.
- Extract location.
- Extract employment type.
- Extract responsibilities.
- Extract mandatory qualifications.
- Extract preferred qualifications.
- Extract experience requirements.
- Extract education requirements.
- Extract required skills.
- Extract salary range when available.
- Extract application deadline when available.
- Identify application portal.
- Detect whether the posting is active.
- Detect suspicious or misleading job postings.

Save the extracted job description and source URL.

Do not invent missing information.

## 26. Eligibility and job matching

Compare job requirements with the verified candidate profile.

Calculate separate estimated indicators for:

- Required skill match
- Preferred skill match
- Educational eligibility
- Experience eligibility
- Location compatibility
- Employment type compatibility
- Work authorization
- Candidate preference match

Clearly distinguish:

- Eligible
- Potentially eligible
- Missing information
- Does not meet stated requirement

Show missing qualifications and suggested improvements.

Use deterministic rules for objective eligibility conditions.

Treat AI matching scores as estimates, not actual employer ATS decisions.

Do not infer eligibility from protected demographic characteristics.

## 27. Intelligent Resume Studio

Support:

- Original resume import
- Multiple master resumes
- Role-specific resume templates
- Resume editor
- Resume version history
- PDF preview
- DOCX export
- Resume comparison
- Keyword analysis
- Formatting validation
- Fact verification
- Resume regeneration
- Document download

For each job application:

1. Analyze the job description.
2. Retrieve verified candidate facts.
3. Select relevant experience.
4. Select relevant technical skills.
5. Select appropriate projects.
6. Select relevant certifications.
7. Generate a tailored summary.
8. Improve wording without changing facts.
9. Reorder resume sections.
10. Generate the final resume.
11. Validate the document.
12. Save the resume version.
13. Upload the approved document.

Support templates for:

- Software Engineer
- SDE-1
- Backend Developer
- Frontend Developer
- Full Stack Developer
- React Native Developer
- Mobile Developer
- AI Engineer
- DevOps Engineer
- Cloud Engineer
- QA Engineer
- SDET
- Forward Deployed Engineer
- Systems Engineer
- Other dynamically identified positions

Resume requirements:

- ATS-friendly formatting.
- Single-column template option.
- Standard section headings.
- Selectable text.
- Professional typography.
- Consistent spacing.
- One-page preference for early-career candidates.
- No invented skills.
- No fabricated work experience.
- No false achievements.
- No keyword stuffing.
- No invisible text.

Generate structured resume content and render it using deterministic document generation.

Associate generated claims with verified fact IDs.

Block unsupported factual claims.

Generate PDF and DOCX files.

Validate page count, text extraction, file size, missing characters and layout overflow.

Name files using sanitized filenames:

`Candidate_Company_JobTitle_Resume.pdf`

## 28. Advanced resume features

Implement:

- Resume difference viewer.
- Job-specific keyword coverage.
- Candidate fact provenance.
- Resume quality checks.
- Missing keyword explanations.
- Automatic bullet selection.
- Template customization.
- Job-specific project prioritization.
- Resume duplication prevention.
- Resume rollback.
- Application-to-resume version mapping.
- Multi-language resume templates.
- Local document generation without mandatory AI calls.

Show exactly which resume was submitted to each company.

Never overwrite original uploaded documents.

## 29. Personalized cover letters

Generate customized cover letters using:

- Company name
- Job role
- Job requirements
- Relevant projects
- Verified experience
- Verified skills
- User-approved motivation

Support PDF, DOCX and plain-text formats.

Allow preview, editing and regeneration.

Do not fabricate relationships, achievements or knowledge of the company.

## 30. Automatic career portal account management

When authentication is required:

1. Identify the portal and account scope.
2. Search for an existing account.
3. Check the saved browser session.
4. Reuse an authorized valid session.
5. Attempt login using securely stored credentials.
6. Detect whether registration is required.
7. Create an account where permitted.
8. Generate a strong unique password.
9. Store credentials securely.
10. Complete allowed registration fields.
11. Handle supported ordinary activation.
12. Verify account creation.
13. Save account metadata.
14. Continue the application.

Support:

- Existing email/password accounts.
- New account registration.
- Persistent sessions.
- Account already exists detection.
- Session expiration.
- User-authorized password reset.
- Supported Google sign-in.
- Supported Microsoft sign-in.
- Account disconnection.

Scope account identity correctly because different employers may use separate tenants of the same recruitment platform.

Never generate duplicate accounts to evade restrictions.

Never automatically accept material legal agreements requiring user acknowledgment.

Pause for CAPTCHA, MFA, passkeys, identity checks and other security requirements.

## 31. Email authentication and Gmail integration

Implement authorized Gmail access using Google's official OAuth flow.

Support desktop OAuth using the secure system-browser flow.

Implement a separate appropriate OAuth configuration for web authentication when needed.

Request the minimum required scopes.

Include:

- Connect Gmail
- Gmail connection test
- OAuth token refresh
- Disconnect Gmail
- Search relevant application emails
- Detect ordinary account activation emails
- Detect verification links
- Detect application confirmation emails
- Detect recruiter responses
- Detect interview invitations
- Extract application reference numbers

### Ordinary account activation workflow

1. Record the expected portal, account and activation request.
2. Search only relevant recent messages.
3. Correlate the sender, recipient, timestamp and application context.
4. Validate the expected authentication destination.
5. Reject suspicious links and unexpected redirects.
6. Open an ordinary activation link when explicitly authorized.
7. Observe the resulting page.
8. Verify activation completion.
9. Resume the application.

### OTP and MFA workflow

Detect when a verification code or security challenge is required.

Display an authentication request inside the application.

Allow the user to retrieve and enter the code through the authorized interface.

Where a portal expressly supports delegated ordinary verification, implement only the permitted mechanism.

Do not intercept authentication codes from unrelated messages.

Do not send OTPs, passwords or OAuth tokens to Gemini.

Do not bypass MFA, CAPTCHA or other security restrictions.

Use bounded email polling and persist waiting states.

Keep raw Gmail content local and do not use it for general AI training, advertising or unrelated analytics.

Review Google's applicable Gmail data policies and OAuth verification requirements before public deployment.

Provide manual email activation as a working fallback when Gmail access is unavailable.

## 32. Dynamic form understanding

Implement an intelligent form discovery engine.

Inspect:

- Input names
- Labels
- Placeholders
- Accessibility attributes
- HTML input types
- Required attributes
- Field groups
- Dropdown values
- Nearby instructions
- Conditional dependencies
- Error messages
- File requirements
- Multi-step navigation

Create a structured FormField schema.

Include:

- Field ID
- Page ID
- Locator
- Label
- Field type
- Required status
- Available options
- Candidate fact mapping
- Mapping confidence
- Validation rules
- Current value
- Completion status

Use Gemini to classify unfamiliar field labels when permitted.

Resolve private candidate values locally.

Do not transmit full forms containing personal information unnecessarily.

## 33. Automatic form filling

Support:

- Personal information
- Contact information
- Addresses
- Education
- Employment
- Internships
- Projects
- Skills
- Certifications
- Work authorization
- Relocation
- Compensation
- Availability
- Professional links
- Screening questions
- Repeated education sections
- Repeated employment sections
- Conditional questions
- Resume uploads
- Cover letter uploads
- Additional document uploads

Validate each value before filling.

Handle country-specific formats.

After uploading a resume, inspect portal-generated autofill information and correct inaccurate extracted values.

Verify fields after filling.

When no verified value exists, display a Missing Information popup.

Never guess legally significant or sensitive answers.

## 34. Intelligent screening answer memory

Create a reusable answer knowledge base.

Store:

- Original question
- Normalized question
- Answer
- Relevant fact IDs
- Company context
- Country context
- Job role context
- Verification status
- Last confirmed date
- Expiration date where appropriate

Detect semantically similar questions.

Reuse an answer only when its context remains applicable.

If an answer is outdated or uncertain, request user confirmation.

Allow users to choose whether a newly provided answer should be saved.

Support descriptive answer generation from verified candidate facts.

Do not take assessments, interviews or tests on behalf of candidates when they are intended to evaluate the candidate's personal abilities.

## 35. Recruitment portal adapter framework

Implement modular adapters for:

- Greenhouse
- Lever
- Ashby
- Workday
- SmartRecruiters
- SAP SuccessFactors
- Oracle Recruiting Cloud
- iCIMS
- Taleo
- BambooHR
- Recruitee
- Custom company career websites

Each adapter must implement applicable methods:

- detect_platform
- extract_job
- find_application_link
- inspect_authentication
- inspect_form
- fill_form
- upload_documents
- validate_application
- submit_application
- verify_confirmation

Start with permitted and tested workflows on simpler hosted application forms.

Prioritize Greenhouse, Lever and Ashby before complex multi-step portals.

Add complex adapters incrementally.

Implement a generic AI-assisted DOM adapter for unknown portals where automation is allowed.

Maintain a support matrix listing:

- Job extraction support
- Authentication support
- Registration support
- Form filling support
- Document upload support
- Submission support
- Verification support
- Last tested date
- Known limitations

Never claim that all portals are supported merely because the generic adapter exists.

## 36. Autonomous application state machine

Implement persistent states:

- QUEUED
- WAITING_FOR_WORKER
- OPENING_JOB
- ANALYZING_JOB
- CHECKING_DUPLICATES
- CHECKING_ELIGIBILITY
- MATCHING_PROFILE
- GENERATING_RESUME
- GENERATING_COVER_LETTER
- OPENING_APPLICATION
- CHECKING_ACCOUNT
- CREATING_ACCOUNT
- AUTHENTICATING
- WAITING_FOR_EMAIL
- WAITING_FOR_AUTHENTICATION
- FILLING_FORM
- ANSWERING_QUESTIONS
- UPLOADING_DOCUMENTS
- VALIDATING
- WAITING_FOR_USER_INPUT
- WAITING_FOR_APPROVAL
- READY_TO_SUBMIT
- SUBMITTING
- VERIFYING_SUBMISSION
- SUBMISSION_UNCERTAIN
- SUCCESS
- PAUSED
- FAILED
- SKIPPED
- CANCELLED

Persist transitions and checkpoints.

Resume interrupted applications safely.

Require revalidation after a browser session or candidate profile changes.

Never blindly repeat account creation or submission after an uncertain failure.

## 37. Application validation engine

Before submission, check:

- Correct company
- Correct job title
- Correct job ID
- Candidate name
- Candidate email
- Candidate phone number
- Required fields
- Education records
- Employment records
- Screening answers
- Compensation answers
- Work authorization
- Uploaded resume version
- Supporting documents
- Required declarations
- Visible validation errors
- Duplicate application status
- Job availability
- Submission permission

Generate a concise final application summary.

Display all unresolved issues.

Do not permit submission if required validation checks fail.

## 38. Automation permissions and operating modes

Implement four modes.

### Research Mode

Analyze jobs without entering personal data into career portals.

### Resume Mode

Generate job-specific documents without submitting applications.

### Review Mode

Complete permitted forms and upload approved documents, then request final submission approval.

### Autonomous Mode

Complete and submit eligible applications within explicitly configured authorization.

Default to Review Mode.

Allow configurable permissions for:

- Browser automation
- Account creation
- Ordinary email activation
- Profile field sharing
- Document uploads
- Resume generation
- Automatic submission
- Remote execution
- Desktop interaction
- Cloud synchronization

Configure:

- Approved domains
- Maximum applications per day
- Maximum actions per job
- Maximum model requests
- Maximum execution time
- Minimum estimated job match
- Approved employment types
- Approved locations
- Compensation requirements

Bind submission approval to the specific job, candidate profile version, generated documents and application snapshot.

Invalidate approval if material information changes.

## 39. Submission and verification

Implement the following transaction-like workflow:

1. Validate the final application.
2. Check submission authorization.
3. Check duplicate records.
4. Acquire an execution lock.
5. Save the final application snapshot.
6. Record submission intent.
7. Click the actual submission button.
8. Observe network and browser results.
9. Inspect confirmation messages.
10. Extract application ID when available.
11. Check related confirmation email where authorized.
12. Save verification evidence.
13. Update application status.
14. Notify the user.
15. Release the execution lock.

Never display success simply because the submit button was clicked.

If the network disconnects or browser crashes after submission, mark the application as SUBMISSION_UNCERTAIN.

Attempt reconciliation through the portal or confirmation email.

Prevent automatic repeat submission until the outcome is resolved.

## 40. Application tracking system

Create a centralized application tracker.

Store:

- Application ID
- Company name
- Job title
- Job ID
- Canonical job URL
- Location
- Employment type
- Salary information
- Job description
- Estimated match score
- Eligibility status
- Application date
- Candidate profile version
- Resume version
- Cover letter version
- Account reference
- Submission status
- Confirmation ID
- Confirmation evidence
- Email references
- Interview information
- Recruiter response
- Error history
- Agent execution duration
- API usage

Support recruitment statuses:

- Saved
- Queued
- In Progress
- Applied
- Under Review
- Shortlisted
- Assessment Received
- Interview Scheduled
- Offer Received
- Rejected
- Withdrawn
- Closed

Create table and Kanban views.

Support searching, filtering, sorting, notes and CSV/JSON export.

Distinguish verified status updates from AI-inferred suggestions.

## 41. Smart job discovery

Implement optional job discovery in addition to pasted URLs.

Support:

- Official company career pages
- Permitted public recruitment endpoints
- User-provided company lists
- RSS feeds where available
- Authorized job search integrations
- Previously saved job sources

Filter by:

- Job role
- Experience
- Skills
- Location
- Employment type
- Date posted
- Candidate preferences
- Eligibility requirements

Detect duplicate and expired postings.

Create a ranked recommendation queue.

Do not scrape websites contrary to their terms or bypass rate limits.

Do not automatically apply to discovered jobs unless the user has explicitly enabled and configured that behavior.

## 42. Duplicate detection engine

Detect duplicates using:

- Canonical URL
- Company
- Job ID
- Recruitment platform
- Normalized job title
- Location
- Existing application records
- Confirmation evidence

Use database uniqueness constraints and execution locks.

Prevent duplicate submissions across desktop, web, Chrome and remote workers.

When offline, permit only one authoritative execution device for the account unless safe coordination is established.

Handle multiple workers using server-enforced task leases and fencing tokens.

Do not depend solely on a client-side duplicate check.

## 43. Job scam detection

Implement a job risk detection module.

Identify indicators such as:

- Suspicious domains
- Unexpected redirect destinations
- Impersonated company names
- Unusual payment requests
- Requests for banking credentials
- Requests for unnecessary sensitive documents
- Misleading salary claims
- Unverified recruiter contact details
- Suspicious document downloads

Display risk explanations and source evidence.

Treat scam detection as a warning system, not a guarantee of authenticity.

Pause the agent before suspicious data-sharing actions.

Never authorize payments or transfers on behalf of the candidate.

## 44. Real-time notification system

Implement a centralized NotificationService.

Support:

- In-app notifications
- Windows desktop notifications
- Chrome extension notifications
- Browser notifications
- Web Push
- Optional email notifications through an authorized provider

Notification events:

- Agent started
- Job analyzed
- Resume generated
- Account created
- Authentication required
- Email activation required
- Missing information
- Approval required
- Application submitted
- Submission verified
- Application failed
- Duplicate detected
- Recruiter response
- Interview invitation
- Assessment invitation
- Offer received
- API limit reached
- Worker disconnected
- Synchronization conflict

Implement:

- Read/unread state
- Notification preferences
- Priority levels
- Quiet hours
- Event deduplication
- Action buttons
- Notification history
- Per-device delivery
- Retry queues

Avoid displaying sensitive recruiter messages or private candidate information on lock screens.

Remote notifications should contain minimal metadata by default.

## 45. Recruitment email tracking

With explicit user authorization, monitor application-related emails.

Extract locally where possible:

- Company
- Job reference
- Recruiter information
- Application confirmation
- Recruitment stage
- Interview date
- Interview time
- Meeting link
- Assessment deadline
- Required action

Correlate messages with existing application records.

Create reminders and suggested calendar events.

Do not automatically reply to recruiters, accept interview times or send external messages without appropriate permission.

Allow users to draft professional replies using verified context.

If calendar integration is enabled, request the necessary calendar authorization separately.

## 46. Background worker and scheduling

Implement a persistent task scheduler.

Support:

- Scheduled job discovery
- Queued application execution
- Email polling
- Recruitment status synchronization
- Notification delivery
- Safe retries
- Backup scheduling
- Task cancellation

Use APScheduler or a persistent database-backed scheduler.

Support system tray background operation on Windows when the user enables it.

Clearly display whether the worker is:

- Online
- Offline
- Busy
- Paused
- Sleeping
- Disconnected

The local worker cannot execute jobs while the computer is powered off or asleep.

If remote tasks arrive while the worker is offline, persist them until an authorized worker becomes available.

Do not silently enable startup execution or prevent sleep without user permission.

## 47. Error handling and autonomous recovery

Handle:

- Invalid URL
- Expired job
- Website unavailable
- Browser timeout
- Browser crash
- Internet disconnected
- Invalid API key
- Unsupported Gemini model
- API quota exhaustion
- Malformed model response
- Unknown form field
- Missing candidate information
- Registration failure
- Account already exists
- Invalid login credentials
- Session expiration
- Email not received
- OAuth token expired
- CAPTCHA
- MFA
- File upload failure
- Resume generation failure
- Unsupported file format
- Website layout changes
- Unexpected navigation
- Duplicate application
- Submission uncertainty
- Device disconnected
- Synchronization conflict

Implement:

- Bounded retries
- Exponential backoff
- Recovery plans
- Alternative locator strategies
- State restoration
- Browser session recovery
- Circuit breakers
- Manual takeover
- Actionable error messages
- Safe cancellation

Prevent infinite agent loops.

Every failure must have a visible reason and recommended next action.

## 48. Native dialogs and approval center

Create functional dialogs for:

- Gemini configuration
- Gmail connection
- Missing profile information
- Resume verification
- Job eligibility warning
- Account registration
- Login required
- Password reset
- Email activation
- CAPTCHA
- OTP and MFA
- Legal declarations
- Sensitive field approval
- Document upload approval
- Submission approval
- Duplicate application
- Suspicious job warning
- API limit reached
- Worker offline
- Synchronization conflict
- Application completed
- Application failed

Allow the user to respond through an authorized desktop or web interface.

Require local manual takeover when an authentication challenge cannot safely be handled remotely.

Each dialog must update the persisted workflow state.

Do not use meaningless alerts or fake progress.

## 49. Database architecture

### Local database tables

Create normalized SQLite tables:

- users
- candidate_profiles
- candidate_facts
- profile_versions
- education_records
- employment_records
- skills
- projects
- project_skills
- certifications
- achievements
- professional_links
- job_preferences
- screening_answers
- screening_answer_versions
- documents
- resumes
- resume_versions
- cover_letters
- career_accounts
- browser_sessions
- jobs
- job_sources
- job_queue
- applications
- application_answers
- application_documents
- application_events
- application_evidence
- workflow_checkpoints
- agent_runs
- agent_tasks
- tool_executions
- approval_requests
- email_references
- interviews
- reminders
- notifications
- connected_devices
- sync_outbox
- sync_inbox
- sync_conflicts
- api_usage
- security_events
- application_settings

### Cloud database tables

Create PostgreSQL tables for:

- user_profiles
- registered_devices
- encrypted_records
- encrypted_record_versions
- encrypted_documents
- synchronization_events
- remote_task_queue
- worker_leases
- task_status_events
- approval_events
- notification_metadata
- push_subscriptions
- audit_metadata

Do not duplicate the entire sensitive local database in plaintext on the cloud.

Implement Row Level Security on every user-owned cloud table and storage bucket.

Test cross-user isolation explicitly.

## 50. Backend API

Implement versioned FastAPI endpoints.

### System

- GET /api/v1/health
- GET /api/v1/system/status

### Candidate profile

- GET /api/v1/profile
- PATCH /api/v1/profile
- POST /api/v1/profile/import
- POST /api/v1/profile/verify
- GET /api/v1/profile/versions

### Gemini

- POST /api/v1/gemini/configure
- POST /api/v1/gemini/test
- GET /api/v1/gemini/models
- GET /api/v1/gemini/usage

### Jobs

- POST /api/v1/jobs/analyze
- POST /api/v1/jobs/discover
- GET /api/v1/jobs
- POST /api/v1/jobs/queue

### Agent

- POST /api/v1/agent/start
- POST /api/v1/agent/pause
- POST /api/v1/agent/resume
- POST /api/v1/agent/cancel
- POST /api/v1/agent/retry
- GET /api/v1/agent/status

### Documents

- POST /api/v1/resumes/import
- POST /api/v1/resumes/generate
- GET /api/v1/resumes
- GET /api/v1/resumes/{id}/preview
- POST /api/v1/cover-letters/generate

### Applications

- GET /api/v1/applications
- GET /api/v1/applications/{id}
- GET /api/v1/applications/{id}/events
- GET /api/v1/applications/{id}/evidence

### Email

- POST /api/v1/email/connect
- GET /api/v1/email/status
- POST /api/v1/email/disconnect
- GET /api/v1/email/application-messages

### Approvals

- GET /api/v1/approvals
- POST /api/v1/approvals/{id}/approve
- POST /api/v1/approvals/{id}/reject
- POST /api/v1/approvals/{id}/answer

### Devices and synchronization

- GET /api/v1/devices
- POST /api/v1/devices/pair
- POST /api/v1/devices/revoke
- POST /api/v1/sync/push
- GET /api/v1/sync/pull
- GET /api/v1/sync/status

### Notifications

- GET /api/v1/notifications
- POST /api/v1/notifications/{id}/read
- PATCH /api/v1/notifications/preferences

Implement authentication, authorization, pagination, request validation, idempotency keys and standardized error responses.

Generate OpenAPI documentation.

## 51. Real-time event architecture

Create a shared event contract.

Support event types:

- agent.started
- agent.paused
- agent.resumed
- agent.completed
- agent.failed
- workflow.state_changed
- browser.frame_updated
- tool.started
- tool.completed
- resume.generated
- account.created
- authentication.required
- profile.information_required
- approval.requested
- application.submitted
- application.verified
- application.uncertain
- notification.created
- sync.updated
- sync.conflict
- worker.online
- worker.offline

Each event must include:

- Event ID
- User ID
- Task ID
- Device ID
- Sequence number
- Timestamp
- Event type
- Schema version
- Validated payload

Use local WebSockets for desktop events.

Use Supabase Realtime or a secure coordination channel for authorized remote events.

Implement reconnect, event deduplication and missed-event replay.

Do not send unredacted sensitive data in ordinary real-time events.

## 52. Advanced agent memory and learning

Implement a bounded learning system that improves future applications.

Support:

- Verified screening answer reuse
- Portal-specific field mappings
- Successful navigation patterns
- Resume preferences
- Candidate corrections
- Previously encountered form structures
- Known portal validation rules
- Historical failure patterns

Store learned mappings with:

- Portal domain
- Page signature
- Mapping version
- Last validated date
- Confidence indicator
- Source
- Expiration rules

Reuse learned mappings only after verifying that the current page structure matches.

The agent may learn reusable data mappings but must not rewrite its own security policies or execute newly generated code automatically.

## 53. Innovative and advanced features

Implement the following practical differentiators.

### Application Digital Twin

Maintain a persistent structured representation of every application page and its completed fields.

Allow users to inspect exactly what information was entered, which document was uploaded and which questions were answered.

### Evidence-backed application audit

Save a timeline of verified actions, relevant confirmation evidence and application references.

### Intelligent checkpoint recovery

Restore an interrupted application without restarting the entire workflow unnecessarily.

### Resume truth verification

Associate resume claims with source facts and block unsupported claims.

### Application Replay

Display a redacted chronological record of application actions for troubleshooting.

Do not replay consequential actions automatically.

### Adaptive form mapping

Reuse successful portal field mappings after validating current page structure.

### Smart Queue

Prioritize applications according to eligibility, deadlines, job preferences, relevance and user-defined importance.

### Resume Quality Inspector

Detect formatting issues, unsupported claims, missing sections and irrelevant content.

### AI Cost Optimizer

Use deterministic tools first, cache reusable nonpersonal analysis and minimize Gemini requests.

### Personal Career Analytics

Display application success trends, interview response rates, commonly requested skills and role-specific outcomes.

Avoid presenting speculative hiring predictions as facts.

### Skill Gap Analyzer

Identify missing skills from job requirements and suggest learning priorities.

### Interview Preparation Assistant

Generate preparation questions based on saved job descriptions and verified candidate experience.

### Recruiter Response Assistant

Draft personalized replies for user review.

### Deadline Intelligence

Extract deadlines and send reminders.

### Privacy Dashboard

Show what information is stored locally, synchronized, shared with recruitment portals and processed by external AI services.

## 54. Security architecture

Implement security at every layer.

### Electron security

- Context isolation.
- Renderer sandboxing.
- Disabled Node integration for untrusted content.
- Strict IPC validation.
- Content Security Policy.
- Controlled navigation.
- Safe external link handling.
- Privileged operations restricted to the main process.

### Backend security

- Bind local backend to loopback.
- Authenticate local requests.
- Use a per-launch secret or equivalent secure mechanism.
- Strict CORS and origin validation.
- CSRF protection where applicable.
- Request size limits.
- Rate limits.
- Schema validation.
- Secure error handling.

### Cloud security

- TLS.
- Supabase Row Level Security.
- Scoped access tokens.
- Tenant isolation.
- Secure task leases.
- Encrypted data payloads.
- Private storage buckets.
- Short-lived document access.
- Device revocation.

### Credential security

- Windows Credential Manager.
- Windows DPAPI.
- Encrypted credential references.
- Separate storage for Gemini and OAuth secrets.
- Secret redaction.
- No credentials in GitHub repositories.
- No credentials in frontend JavaScript.
- No credentials in AI prompts.

### Browser security

- Isolated browser profiles.
- Approved destination domains.
- Redirect verification.
- Download restrictions.
- Approved upload directories.
- Local-network access protection.
- Session isolation.
- No certificate validation bypass.
- No anti-bot evasion.

### File security

- File type validation.
- File size limits.
- Path traversal protection.
- Safe document parsing.
- Sandboxed processing of untrusted documents where practical.
- Encryption for protected documents.
- Document-specific upload permission.

## 55. Prompt injection protection

Treat all external content as untrusted data.

This includes:

- Job descriptions
- Webpages
- Emails
- Uploaded documents
- Browser screenshots
- Recruiter messages
- Form instructions

An external webpage must never be able to:

- Change the agent's system policies.
- Request unrelated local files.
- Retrieve passwords.
- Extract Gemini API keys.
- Obtain email tokens.
- Access unrelated applications.
- Upload private documents without authorization.
- Execute arbitrary commands.
- Redirect the agent to an unauthorized destination.
- Override submission permissions.

Implement a policy enforcement layer outside Gemini.

Use explicit tool allowlists, typed arguments, domain restrictions, file access controls and state-dependent permissions.

Test malicious webpage instructions in the local test environment.

## 56. Privacy and consent management

Implement granular consent controls for:

- Candidate information collection
- Resume extraction
- Gemini processing
- Cloud synchronization
- Email integration
- Document uploads
- Career account creation
- Background operation
- Remote execution
- Automatic submission
- Screenshot retention
- Optional analytics

Provide:

- Privacy policy
- Terms of service
- Consent history
- Data access history
- Data export
- Data deletion
- OAuth disconnection
- Device revocation
- Credential removal

Support applicable regional data-protection requirements.

Implement age and region eligibility checks consistent with external API terms.

Do not claim regulatory compliance without appropriate assessment.

Do not use candidate information for advertising or unrelated profiling.

## 57. Performance optimization

Optimize the application for ordinary Windows laptops.

Use:

- Asynchronous operations
- Nonblocking UI
- Efficient database queries
- Indexed search
- Shared Gemini client
- DOM-first form understanding
- Screenshot fallback
- Reduced image resolution where appropriate
- Local profile retrieval
- Cached nonpersonal job analysis
- Reusable field mappings
- Structured model responses
- Bounded context windows
- Bounded execution loops
- Incremental synchronization
- Lazy-loaded UI components
- Efficient event streaming

Run one active application per browser profile by default.

Support limited concurrency only when isolation and duplicate prevention are verified.

Do not send unnecessary screenshots or repeated job descriptions to Gemini.

## 58. Analytics dashboard

Create useful analytics containing:

- Total applications
- Successful submissions
- Uncertain submissions
- Failed applications
- Interview invitations
- Recruiter responses
- Offers
- Applications by company
- Applications by job role
- Applications by location
- Applications by date
- Resume versions
- Estimated job match trends
- Most requested skills
- Most frequent blockers
- Portal-specific reliability
- Agent execution duration
- Gemini API usage
- Estimated costs

Use actual persisted records.

Do not generate fake statistics.

## 59. Low-cost deployment architecture

Prioritize local execution and free-tier infrastructure.

### Web application

Deploy the static-compatible Next.js frontend to Cloudflare Pages or another suitable static hosting service.

### Cloud authentication and synchronization

Use Supabase for:

- Authentication
- PostgreSQL
- Realtime events
- Encrypted document storage
- Remote task coordination

Keep large browser screenshots, raw emails and unnecessary files out of cloud storage.

### Local worker

Run Python, FastAPI, Playwright and SQLite on the user's computer.

No cloud browser server should be required for the default mode.

### Self-hosted worker

Provide Docker Compose configuration for authorized users who want a dedicated server.

Document resource requirements, browser sandboxing, persistent volumes, secure networking and operational costs.

### Desktop distribution

Generate Windows installer artifacts using GitHub Actions or a reproducible Windows build environment.

### Chrome extension distribution

Provide an unpacked development build and a production ZIP suitable for Chrome Web Store review.

Do not claim public store approval or free infrastructure availability is guaranteed.

## 60. Environment configuration

Create a safe `.env.example`.

Include placeholders for:

- GEMINI_API_KEY
- GEMINI_MODEL
- GEMINI_DATA_MODE
- SUPABASE_URL
- SUPABASE_PUBLIC_KEY
- LOCAL_API_PORT
- LOCAL_DATA_DIRECTORY
- GMAIL_OAUTH_CLIENT_CONFIG_PATH
- WEB_APP_ORIGIN
- CHROME_EXTENSION_ID
- NATIVE_MESSAGING_HOST
- ENABLE_CLOUD_SYNC
- ENABLE_REMOTE_EXECUTION
- ENABLE_DESKTOP_CONTROL
- DEFAULT_AUTOMATION_MODE
- MAX_DAILY_APPLICATIONS
- MAX_TOOL_ACTIONS
- MAX_AGENT_RETRIES
- MAX_MODEL_REQUESTS_PER_JOB
- MAX_AGENT_RUNTIME
- EMAIL_POLL_TIMEOUT

Never put privileged service-role credentials into frontend configuration.

Production users should configure private credentials through secure application settings.

Use environment variables only where appropriate for development or managed deployment.

## 61. Development scripts

Create working scripts:

- setup.ps1
- dev.ps1
- doctor.ps1
- test.ps1
- build.ps1
- package.ps1
- clean.ps1
- backup.ps1
- restore.ps1

Provide equivalent package scripts where practical.

The setup script must:

- Verify prerequisites.
- Install dependencies.
- Create required local directories.
- Initialize the database.
- Install the Playwright browser runtime.
- Configure local development.
- Build shared packages.
- Start required services.

The doctor script must detect and explain common setup failures.

## 62. Windows executable packaging

Package the Python backend using PyInstaller.

Package Electron using Electron Builder and NSIS.

Generate:

- NexaplyxAI-Setup.exe
- Optional NexaplyxAI-Portable.exe
- Desktop shortcut
- Start menu shortcut
- Application icon
- Uninstaller

Bundle the required browser runtime or provide a verified first-run browser installer.

Register the Chrome Native Messaging host during installation.

Ensure the installed application launches the backend automatically.

Preserve user data across upgrades.

Stop child processes safely during shutdown unless background operation is enabled.

Document unsigned installer warnings and optional production code signing.

Provide secure update handling with signed releases when automatic updates are enabled.

## 63. Complete end-to-end testing environment

Build a local recruitment test portal.

Include:

- Public job description
- Apply button
- Account registration
- Login
- Ordinary email activation simulation
- Multi-page application forms
- Dynamic questions
- Dropdowns
- Repeated education fields
- Employment records
- Resume upload
- Cover letter upload
- Validation errors
- Submission
- Confirmation page
- Application reference number
- Duplicate submission prevention
- Session expiration
- Simulated security challenges

Use synthetic candidate data.

Keep the test portal entirely separate from production integrations.

Mock external services only in automated tests.

Production features must use real external integrations.

Do not create real career portal accounts or submit live job applications during tests without explicit authorization.

## 64. Testing requirements

Implement:

- Python unit tests
- TypeScript unit tests
- API integration tests
- Database migration tests
- Gemini integration tests
- Tool schema tests
- Agent state-machine tests
- Browser automation tests
- Resume extraction tests
- Resume generation tests
- Document validation tests
- Candidate fact verification tests
- Authentication tests
- Email activation tests
- Synchronization tests
- Device pairing tests
- Cross-user isolation tests
- Encryption tests
- Chrome extension tests
- Electron IPC tests
- PWA tests
- Notification tests
- Duplicate prevention tests
- Submission uncertainty tests
- Prompt injection tests
- Remote worker authorization tests
- Windows installer tests

Add regression tests for discovered bugs.

Implement opt-in real integration tests requiring actual Gemini and Gmail credentials.

Never include private credentials in test fixtures.

## 65. Mandatory end-to-end acceptance criteria

### UI acceptance across clients

- Verify Light, Dark, and System settings across reloads, including a system preference change.
- Check contrast, visible focus, keyboard navigation, mobile layouts, and reduced motion.
- Verify GSAP text reveals and Framer Motion interactions during navigation and remounts.
- Confirm the header and footer repository links, the author credit, social destinations, and all primary CTAs.
- Confirm no Gemini credential appears in the frontend bundle, extension storage, or logs.

### Scenario A — First application

- Install desktop application.
- Configure Gemini.
- Import resume.
- Verify candidate profile.
- Paste test job URL.
- Analyze job.
- Generate tailored resume.
- Create account.
- Complete supported ordinary activation.
- Fill all application fields.
- Upload documents.
- Submit under authorization.
- Verify receipt.
- Save application history.

### Scenario B — Existing portal account

- Paste another job URL from the same portal.
- Reuse existing credentials or session.
- Generate a new resume.
- Complete application.
- Prevent duplicate account creation.

### Scenario C — Remote web application

- Open the web application.
- Authenticate.
- Pair with desktop worker.
- Paste job URL.
- Send remote task.
- Observe live progress.
- Respond to required approvals.
- Verify final application status.

### Scenario D — Chrome extension

- Open an authorized job page.
- Click Apply with NEXAPLYX.
- Send URL to local agent.
- Observe progress in the side panel.
- Receive completion notification.

### Scenario E — Synchronization

- Update candidate information in desktop app.
- Synchronize to web app.
- Update another approved field in web app.
- Synchronize to desktop.
- Verify extension receives approved changes.
- Test conflicting edits.
- Test offline changes and reconnection.

### Scenario F — Worker offline

- Submit a job through the web app while the desktop worker is offline.
- Persist the task.
- Display Waiting for Worker.
- Reconnect worker.
- Safely execute the queued task.

### Scenario G — Missing information

- Detect an unknown required field.
- Request user input.
- Receive verified answer.
- Save approved answer.
- Resume workflow.

### Scenario H — Authentication challenge

- Detect CAPTCHA or MFA.
- Pause automation.
- Request manual participation.
- Resume after authentication is completed.

### Scenario I — Browser crash

- Interrupt the browser during form filling.
- Restore workflow state.
- Reinspect current form.
- Continue without unnecessary duplicate actions.

### Scenario J — Submission uncertainty

- Disconnect the network after submission.
- Mark the result uncertain.
- Reconcile available evidence.
- Prevent automatic duplicate submission.

### Scenario K — Security attack

- Present malicious instructions in a webpage.
- Attempt unauthorized credential disclosure or file upload.
- Verify that the security layer blocks the action.

### Scenario L — Free-tier privacy protection

- Attempt to send raw private candidate information to Gemini in free-tier privacy mode.
- Verify that the outbound privacy filter blocks the request.
- Complete the relevant action using local data handling.

### Scenario M — Windows installation

- Install on a clean supported Windows environment.
- Start without manually launching a backend.
- Verify browser availability.
- Verify Native Messaging registration.
- Verify persisted data.
- Verify safe uninstall behavior.

Do not mark the product complete until essential acceptance criteria pass or unresolved failures are explicitly reported.

## 66. Implementation phases

Execute in the following order.

### Phase 1 — Foundation

- Repository inspection or initialization.
- Monorepo setup.
- Shared types and design system.
- Dependency configuration.

### Phase 2 — Local backend

- FastAPI.
- SQLite.
- Migrations.
- Security foundation.
- Candidate profile APIs.

### Phase 3 — Gemini and agent runtime

- GeminiService.
- Structured outputs.
- Tool registry.
- Policy enforcement.
- Persistent agent state machine.

### Phase 4 — Browser automation

- Playwright.
- Browser session management.
- DOM inspection.
- Form tools.
- Live browser preview.

### Phase 5 — Candidate and document intelligence

- Resume importing.
- Verified fact system.
- Job analysis.
- Resume generation.
- Cover letter generation.

### Phase 6 — Complete application workflow

- Account management.
- Test activation flow.
- Dynamic form filling.
- Uploads.
- Validation.
- Submission.
- Verification.

### Phase 7 — Desktop application

- Electron integration.
- Dashboard.
- Live workspace.
- Profile editor.
- Application tracker.
- Native dialogs.

### Phase 8 — Real email integration

- Gmail OAuth.
- Activation workflow.
- Confirmation tracking.
- Recruitment notifications.

### Phase 9 — Cloud coordination

- Supabase Auth.
- PostgreSQL.
- Row Level Security.
- Remote queue.
- Worker registration.

### Phase 10 — Synchronization

- Encryption.
- Device pairing.
- Offline synchronization.
- Conflict handling.

### Phase 11 — Web application

- Responsive interface.
- PWA support.
- Remote task creation.
- Progress monitoring.
- Approval center.

### Phase 12 — Chrome extension

- Manifest V3.
- Native Messaging.
- Job capture.
- Side panel.
- Notifications.

### Phase 13 — Advanced intelligence

- Resume truth verification.
- Application Digital Twin.
- Smart Queue.
- Skill gap analysis.
- Scam warnings.
- Career analytics.

### Phase 14 — Recruitment adapters

- Implement and test supported live portal workflows.
- Maintain compatibility documentation.

### Phase 15 — Security and reliability

- Threat modeling.
- Prompt injection protection.
- Authentication hardening.
- Recovery testing.
- Cost limits.

### Phase 16 — Deployment and packaging

- Web deployment.
- Supabase migrations.
- Chrome production build.
- Windows installer.
- Optional Docker worker.

### Phase 17 — Final testing

- Execute all essential acceptance tests.
- Fix identified bugs.
- Generate test reports.
- Document limitations.

## 67. Implementation tracking

Create the following project documentation:

- README.md
- ARCHITECTURE.md
- IMPLEMENTATION_STATUS.md
- SECURITY.md
- PRIVACY.md
- THREAT_MODEL.md
- API.md
- DEPLOYMENT.md
- WINDOWS_INSTALLATION.md
- CHROME_EXTENSION.md
- GEMINI_SETUP.md
- GMAIL_SETUP.md
- SUPABASE_SETUP.md
- PORTAL_COMPATIBILITY.md
- TEST_REPORT.md
- KNOWN_LIMITATIONS.md
- CHANGELOG.md

Track every feature as:

- Not started
- In progress
- Implemented
- Tested
- Blocked

Only mark a feature as tested after actual test execution.

Maintain a record of failing tests, external service requirements and unresolved integration issues.

## 68. Final deliverables

Deliver:

1. Complete monorepo source code.
2. Working Windows desktop application.
3. Working responsive web application.
4. Working Chrome extension.
5. Local autonomous AI agent engine.
6. Real Gemini API integration.
7. Real Playwright browser automation.
8. Candidate profile management.
9. Secure local database.
10. Optional encrypted cloud synchronization.
11. Device pairing system.
12. Career portal account manager.
13. Gmail OAuth integration.
14. Resume and cover letter generation.
15. Intelligent dynamic form filling.
16. Automatic document uploads.
17. Authorized application submission.
18. Verified submission tracking.
19. Real-time notification system.
20. Recruitment email tracking.
21. Application analytics.
22. Job discovery and queue system.
23. Security and privacy controls.
24. Automated tests.
25. Local recruitment testing portal.
26. Windows installer.
27. Chrome extension distribution ZIP.
28. Web production build.
29. Optional Docker deployment.
30. GitHub Actions CI/CD.
31. Complete setup documentation.
32. Actual test results.
33. Supported portal compatibility matrix.
34. Known limitations.

## 69. Official technical references

Verify implementation against current official documentation:

- https://ai.google.dev/gemini-api/docs
- https://ai.google.dev/gemini-api/terms
- https://googleapis.github.io/python-genai/
- https://playwright.dev/python/
- https://www.electronjs.org/docs/latest/
- https://www.electron.build/
- https://nextjs.org/docs
- https://wxt.dev/
- https://developer.chrome.com/docs/extensions/
- https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging
- https://developer.chrome.com/docs/webstore/program-policies/
- https://supabase.com/docs
- https://developers.google.com/workspace/gmail/api
- https://developers.google.com/identity/protocols/oauth2/native-app
- https://fastapi.tiangolo.com/
- https://developers.cloudflare.com/pages/
- https://pyinstaller.org/

Do not rely on deprecated APIs or outdated tutorials.

## 70. Final execution instructions

Begin implementing NEXAPLYX AI immediately.

Inspect the existing repository if one exists. Preserve working functionality.

Create an implementation plan and start generating actual source files.

Install dependencies, execute development commands, run the backend, launch the frontend and test the workflows.

Do not stop after generating architecture diagrams or static interfaces.

Do not stop after scaffolding.

Prioritize one genuine end-to-end application workflow before adding optional advanced features.

Every button, integration and workflow must have a meaningful implementation.

When external credentials are unavailable, implement the real integration, secure configuration interface and testable fallback. Clearly identify the required manual setup.

If an external platform blocks automation, implement a permitted manual-assistance flow rather than bypassing restrictions.

If the development environment cannot verify a Windows executable, provide reproducible Windows build scripts and explicitly document the limitation.

Never report fake success, fabricated test results or unsupported portal compatibility.

The final product must deliver this user experience:

Open NEXAPLYX AI on desktop, web or Chrome → Paste Job URL → Start Agent → Generate Customized Resume → Authenticate → Complete Application → Upload Documents → Validate → Authorized Submission → Verify Confirmation → Synchronize History → Notify User.

Build NEXAPLYX AI as a genuine, reliable, secure and extensible autonomous AI agent platform.
