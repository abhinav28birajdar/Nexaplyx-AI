# NEXAPLYX AI security

For a suspected vulnerability, contact the repository owner privately. Include the affected version or commit, the affected component, and the expected and observed behavior. Use synthetic data and remove credentials, application documents, and personal details from reports.

The desktop and Chrome bridge use a loopback-only agent with separate credentials. The Chrome native host permits the extension origin registered with the host. The paired web workspace uses expiring sessions, a same-origin request check, and an application request header.

The local agent reserves a Chrome request ID before starting, pausing, or resuming a job or issuing a dashboard pairing code. A duplicate command in the same session returns a conflict. When a command times out, check its status in the workspace before issuing another command.

Profile transfer files use AES-256-GCM with a fresh 96-bit nonce and a key derived from the export passphrase using scrypt and a fresh 128-bit salt. The format version, salt, and nonce are authenticated as associated data. The local agent bounds the input and serializes key derivation. [Authenticated encryption documentation](https://cryptography.io/en/50.0.2/hazmat/primitives/aead/) · [Scrypt documentation](https://cryptography.io/en/50.0.2/hazmat/primitives/key-derivation-functions/#cryptography.hazmat.primitives.kdf.scrypt.Scrypt)

The worker treats postings and model responses as untrusted. It validates the extracted requirements and selects profile facts locally. The generic reader pins requests to checked public IPs while validating TLS for the employer hostname. The native form adapter checks automated access preferences, rechecks the posting fingerprint, and uses an isolated Chromium page with scripts and network requests disabled to encode validated fields. The transport sends one same-origin POST after persisting submission intent. Interrupted or ambiguous results require reconciliation in the employer portal.

The extension limits each contact or resume action to the paired session, recorded profile version and matching active job URL. The production web origin can open an editable job draft in the extension. Starting the worker requires a separate extension action. Greenhouse assistance runs in an isolated Edge context. The development fixture receives synthetic applications and supports account and activation tests.

See the [architecture and compatibility notes](docs/architecture.md) for data locations, runtime controls, supported operations, and verification coverage.
