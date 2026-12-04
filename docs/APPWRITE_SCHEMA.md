# Appwrite data contract

The schema used by the gateway and worker is defined in `backend/schema.py`. Run `python -m backend.provision --plan` to see the exact columns and indexes.

| Resource | Purpose |
| --- | --- |
| candidate_profiles | Current verified facts and explicit cloud, model, upload and submission permissions |
| profile_versions | Immutable history of saved candidate profiles |
| job_queue | One job per candidate and canonical URL, with state, profile version, worker generation, expiry, attempt count and write-ahead submission marker |
| application_events | Timestamped job transitions and employer confirmation evidence |
| worker_registry | Service-only worker heartbeat timestamps |
| worker_leases | Per-candidate execution lease |
| transition_guards | Service-only revision claims that reject two writes from the same starting revision |
| documents | Owner and job metadata for original and generated files |
| migration_imports | Owner-scoped reconciled archives of old workspaces |
| oauth_states | Service-private, expiring Gmail authorizations bound to the user and PKCE verifier |
| gmail_connections | Service-private, encrypted Gmail refresh tokens |
| candidate_files | Private storage bucket for uploaded and generated files |

Table-level and bucket-level permissions are empty. Enable row and file security. Personal rows and files grant read access to the exact Appwrite user. The gateway authenticates Appwrite JWTs and performs owner checks before server-authorized writes. Worker registry and transition guards are private to the server.

Profile saves and job state transitions use Appwrite transactions. A unique revision claim is committed with each transition. An outbound employer POST requires a current profile, permission check and committed send marker. An interrupted sent application moves to uncertain and requires reconciliation. [Appwrite transactions](https://appwrite.io/docs/products/databases/transactions)
