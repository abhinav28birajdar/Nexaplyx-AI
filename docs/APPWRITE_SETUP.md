# Connect Appwrite and deploy

## Appwrite Cloud

1. Create or select the NEXAPLYX staging project in the account owner's Appwrite Console. Copy the project ID and regional endpoint ending in /v1. Register the actual Vercel hostname as a Web platform. Use a stable preview alias during setup. [Appwrite web quickstart](https://appwrite.io/docs/quick-starts/web)
2. Enable email/password authentication and verification email delivery. For Google sign-in, configure the OAuth client in Appwrite and register the callback displayed there with Google. Configure team access and provider restrictions for the intended release audience.
3. Create a temporary provisioning key with database, table, column, index and bucket read/write access. Put it in the deployment secret store as APPWRITE_API_KEY. Set APPWRITE_ENDPOINT, APPWRITE_PROJECT_ID, APPWRITE_DATABASE_ID and WEB_APP_ORIGIN for the provisioning process.
4. Run `python -m backend.provision --plan`, then `python -m backend.provision --apply`. Applying checks existing resources and fails on incompatible schemas or unsafe resource permissions. Run it a second time to verify repeatability. Use a smaller separate runtime key with row, transaction and file read/write access. Revoke the temporary provisioning key after verification. [Appwrite API keys](https://appwrite.io/docs/advanced/security/api-keys)
5. Set NEXT_PUBLIC_APPWRITE_ENDPOINT, NEXT_PUBLIC_APPWRITE_PROJECT_ID and NEXT_PUBLIC_APPWRITE_DATABASE_ID in the matching Vercel environment. Keep APPWRITE_API_KEY exclusively on the Linux services. The browser exchanges the current Appwrite session for a short-lived JWT. [Appwrite JWT authentication](https://appwrite.io/docs/products/auth/jwt)

## Linux gateway and worker

The gateway can also run on demand as an Appwrite Python 3.12 Function while the browser worker is offline. Build a source-only archive with `python -m backend.package_gateway`. Deploy `build/cloud-api.tar.gz` with entrypoint `main.py` and build command `pip install -r requirements.txt`. Set WEB_APP_ORIGIN on the function. Enable only rows.read, rows.write, files.read and files.write on its execution key. Vercel can use APPWRITE_GATEWAY_FUNCTION_ID in place of CLOUD_API_URL. A verified Appwrite session is required for workspace routes. WebSockets and employer submissions run on the long-lived Linux service.

Use Python 3.12 or the included Docker image. Supply the service settings through the host's secret manager. For Compose, place them in an ignored .env.cloud file and run `docker compose build`. On a local staging host the provisioning command is `docker compose run --rm --no-deps api python -m backend.provision --apply`. Start the services using `docker compose up -d`. Set a HTTPS reverse proxy in front of the API on loopback port 8000. The worker requires an unprivileged Chromium-compatible host with user namespaces and a compatible seccomp profile. Check Chromium launch on the actual host before accepting jobs. [Playwright Docker guidance](https://playwright.dev/python/docs/docker)

Point Vercel CLOUD_API_URL at the public HTTPS API origin. Optional live viewing requires NEXT_PUBLIC_LIVE_URL (public wss origin), WORKER_STREAM_URL (internal ws origin) and a random WORKER_STREAM_SECRET of at least 32 characters in both Linux services. Forward WebSocket upgrades to a single gateway process. Input values are masked and frames expire with the connection. Configure a new private Gemini key and an available GEMINI_MODEL if users opt into model-assisted posting analysis.

The Vercel project uses the web-app root with Node 22. Redeploy after changing public settings because Next.js embeds them at build time. Check /health for process health and /ready for a real row read. In a verified test account, open the workspace and confirm the worker appears online. Rehearse a controlled application and confirm that a second account cannot see its files, events or stream. Follow the migration guide before changing the production domain.

## Optional Gmail connection

On Ubuntu hosts with stable Google Chrome installed, set NEXAPLYX_BROWSER_CHANNEL to chrome to use the OS-supported sandboxed executable. The container image uses the bundled Chromium shell by default.

Gmail uses a separate Google OAuth web client. Enable the Gmail API, register the exact WEB_APP_ORIGIN plus /workspace/settings redirect URL, and configure GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET and INTEGRATION_ENCRYPTION_KEY on the gateway. The encryption key must be 32 random bytes encoded in standard Base64. Read-only Gmail access requires consent from each user. Google verification or test-user enrollment may be required. Account settings retrieves subject lines and dates when the user initiates a check. [Google web OAuth guide](https://developers.google.com/identity/protocols/oauth2/web-server)

## Restore a legacy workspace

Use an operator-authorized owner mapping and a backup manifest. `python -m backend.migrate export-row.json --sha256 DIGEST` checks an encrypted legacy record and prompts for its passphrase locally. Add `--apply-to APPWRITE_USER_ID` to create a private, non-executable archive and read it back. Repeated imports reconcile by digest. The source remains available for restoring old records and reviewing promoted candidate facts.
