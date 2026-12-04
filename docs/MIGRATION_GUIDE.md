# Moving existing workspaces to Appwrite

Use this procedure before pointing the production domain at the cloud release. Preserve the tagged v1.6.1 release, source database, and original encrypted exports until affected users have reconciled their records. The migration branch does not establish that any production user's data has moved.

## Inventory and backup

1. Obtain read access to the original project and write access to an isolated Appwrite staging project. Record project identifiers, the export time, and the person authorized to perform the migration. Keep credentials and exports outside the repository and build logs.
2. Record row counts for each legacy table and for the old identity provider. An inaccessible source is an unresolved inventory. A query that fails cannot establish an empty source.
3. Take a consistent read-only snapshot. For every workspace capture `owner_id`, `revision`, `change_id`, `envelope`, and `updated_at`. Create a protected manifest with the row count, the SHA-256 digest of each exact envelope string encoded as UTF-8, and a checksum of the complete export file. Test reading a restored copy. An account with no workspace row can still have browser-local records.
4. Inventory legacy device and job-request identifiers, owners, timestamps, and states in the same snapshot. Restrict access to the inventory. Keep live worker tokens, password hashes, session tokens, and OAuth credentials out of the destination.
5. Identify each browser or device with offline changes. In the old UI, a queued offline change or conflict needs reconciliation before cutover. Preserve the encrypted outbox before selecting a conflict resolution that discards either copy.

The following SQL reports aggregate counts without returning personal fields. Run it with an authorized operator connection against the original project.

```sql
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT
  (SELECT count(*) FROM auth.users) AS accounts,
  (SELECT count(*) FROM public.nexaplyx_workspaces) AS encrypted_workspaces,
  (SELECT count(*) FROM public.nexaplyx_devices) AS registered_devices,
  (SELECT count(*) FROM public.nexaplyx_tasks) AS device_requests;
COMMIT;
```

## What the old release saved

| Source | Contents and recovery |
| --- | --- |
| Encrypted account workspace | The `NX1` envelope contains a profile with name, email and free-text facts, plus tracked jobs. Each job can include its URL, title, company, location, description sections, status and import notice. |
| Unsubmitted browser edits | Stored under `nexaplyx-outbox:<legacy project URL>:<owner UUID>` as `{base,mutation,envelope}`. The authenticated revision for an outbox item is `base + 1`. Compare its mutation and ciphertext with the exported row before importing it as another revision. Preserve both branches of a conflict for owner review. |
| Browser-only tracker | `nexaplyx-jobs-v1` and `nexaplyx-profile-v1` are local to the browser profile and origin. Their values are separate from account vaults. Ask the user to identify which records belong to them. |
| Legacy device requests | `nexaplyx_tasks.encrypted` contains an encrypted URL and analysis mode. Its key depends on the owner, device and passphrase. Stopped, in-flight and uncertain requests need individual review. Archive their state without recreating executable tasks. |
| Windows profile and files | Profiles, job events, local documents and evidence were held on the original Windows machine. A user-exported `.nxprofile` file contains a profile only. Import other user-selected files separately and verify their ownership and content. |

The workspace wire format is `NX1.<base64 salt>.<base64 IV>.<base64 ciphertext with GCM tag>`. The key derives from the UTF-8 sync passphrase using PBKDF2-HMAC-SHA256, 600,000 iterations, a 16-byte salt, and a 256-bit result. AES-GCM uses a 12-byte IV. The authenticated additional data is the UTF-8 string `<original owner UUID>/<revision>/<change_id>`. Changing any of these values before decryption invalidates the record. The legacy account password and the sync passphrase serve different purposes. A passphrase loss can leave the encrypted record recoverable only as an archive. [v1.6.1 workspace codec](https://github.com/abhinav28birajdar/Nexaplyx.ai/blob/v1.6.1/web-app/secure-workspace.ts) · [v1.6.1 outbox handling](https://github.com/abhinav28birajdar/Nexaplyx.ai/blob/v1.6.1/web-app/app/cloud-workspace.tsx)

The desktop backup uses a separate format with the `NXPROFILE\x01` header, scrypt and AES-GCM. Never pass it to the workspace decoder. Device request envelopes also have a separate key derivation and bind the device ID and task ID as associated data. [Desktop backup codec](https://github.com/abhinav28birajdar/Nexaplyx.ai/blob/v1.6.1/backend/profile_backup.py) · [Device queue codec](https://github.com/abhinav28birajdar/Nexaplyx.ai/blob/v1.6.1/web-app/worker-crypto.ts)

## Owner-authorized transfer

1. Have the user establish an Appwrite identity. Bind it to the original identity using authenticated proof of control of both accounts, or a separately reviewed recovery process. An email address or an old UUID typed into a form is insufficient proof.
2. Verify the protected export digest. In an owner-controlled session, use the tagged decoder or a compatible offline tool to decrypt the specific envelope with the original owner UUID, revision, change ID and sync passphrase. Keep the passphrase and decrypted contents out of logs and operator support channels. On authentication failure, retain the encrypted record and report the failure.
3. Show the user a preview. Separate imported candidate facts, tracked history, and ambiguous duplicates. A tracked status of `Applied` is a user-entered status. Preserve its provenance. Create a verified receipt only when a matching, attributable receipt or confirmation evidence exists.
4. Obtain permission to move the selected data into the cloud account. Mark candidate facts as awaiting verification until the user confirms them. Collect fresh cloud-processing and submission permissions separately. Existing approval on a desktop profile grants no cloud submission authority.
5. Use an idempotent import keyed by the verified identity mapping, source revision, mutation, and source record identity. Record target IDs and counts in a per-owner migration ledger. Write into owner-protected rows and files. Collision or revision conflicts require review. Retries must leave existing verified data intact.
6. Let the owner inspect their Appwrite workspace from a separate signed-in session. Verify profile values, job counts, statuses and attachments. For each migrated file compare source and destination SHA-256 digests. Test a different signed-in account and anonymous access against the migrated records and files. Record pass/fail without recording contents.

## Switch traffic and roll back

Run a staging rehearsal that includes two owners, a stale outbox, a wrong passphrase, a repeated import and a prior uncertain submission. Compare source and destination counts, digests, ownership rules and sample restored data. Repeat the source inventory immediately before cutover and reconcile the delta. Keep the source read-only when switching production traffic to avoid divergent writes.

Keep an explicit hold on replaying old queues. Resolve in-flight or uncertain applications from employer evidence before allowing a replacement submission. Leave owners who have not completed verification on a documented recovery path.

If verification fails, pause new dispatches, preserve newly created Appwrite rows and submission evidence, and route the web release back to the last working version. Reconcile any changes created after the switch before reopening writes. Decommissioning or deleting the old project requires separate owner authorization and verified retention and restore records.
