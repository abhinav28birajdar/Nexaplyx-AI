# NEXAPLYX AI security

For a suspected vulnerability, contact the repository owner privately. Include the affected version or commit, the affected component, and the expected and observed behavior. Use synthetic data and remove credentials, application documents, and personal details from reports.

The desktop and Chrome bridge use a loopback-only agent with separate credentials. The Chrome native host permits the extension origin registered with the host. The paired web workspace uses expiring sessions, a same-origin request check, and an application request header.

The local agent reserves a Chrome request ID before starting, pausing, or resuming a job or issuing a dashboard pairing code. A duplicate command in the same session returns a conflict. When a command times out, check its status in the workspace before issuing another command.

Profile transfer files use AES-256-GCM with a fresh 96-bit nonce and a key derived from the export passphrase using scrypt and a fresh 128-bit salt. The format version, salt, and nonce are authenticated as associated data. The local agent bounds the input and serializes key derivation. [Authenticated encryption documentation](https://cryptography.io/en/50.0.2/hazmat/primitives/aead/) · [Scrypt documentation](https://cryptography.io/en/50.0.2/hazmat/primitives/key-derivation-functions/#cryptography.hazmat.primitives.kdf.scrypt.Scrypt)

Treat posting text and Gemini calls as untrusted data. The workflow validates the model's analysis and fact indexes before generating a resume. The development recruitment fixture accepts synthetic applications on its configured loopback origin and requires per-application approval. Live Greenhouse assistance runs in an isolated browser context and hands the prepared form to the candidate for review and submission.

See the [architecture and compatibility notes](docs/architecture.md) for data locations, runtime controls, supported operations, and verification coverage.
