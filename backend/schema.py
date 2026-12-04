"""Shared database contract for the gateway, the provisioning command and the worker."""
TABLES = {
    "candidate_profiles": {"owner":"id", "payload":"medium", "version":"id"},
    "profile_versions": {"owner":"id", "payload":"medium"},
    "job_queue": {"owner":"id", "url":"urltext", "mode":"id", "state":"id", "version":"id",
                  "worker":"id", "generation":"int", "expires":"int", "attempt":"int",
                  "approved":"bool", "sent":"bool", "detail":"medium"},
    "application_events": {"owner":"id", "job":"id", "message":"line"},
    "worker_registry": {"seen":"int"},
    "worker_leases": {"owner":"id", "job":"id", "expires":"int"},
    "documents": {"owner":"id", "job":"id", "kind":"id", "filename":"line"},
    "migration_imports": {"owner":"id", "digest":"line", "payload":"medium"},
}
INDEXES = {
    "job_queue": [("by_owner",["owner"]),("by_state",["state","expires"])],
    "application_events":[("by_job",["job","owner"])],
    "profile_versions":[("by_owner",["owner"])],
    "documents":[("by_job",["job","owner"]),("by_owner",["owner"])],
    "worker_registry":[("by_seen",["seen"])],
    "migration_imports":[("by_owner",["owner"])],
}
BUCKET = "candidate_files"
TABLES["transition_guards"] = {"revision":"int"}
TABLES["oauth_states"] = {"owner":"id","payload":"medium","expires":"int"}
TABLES["gmail_connections"] = {"owner":"id","payload":"medium"}
for mutable_table in ("job_queue","worker_leases","candidate_profiles"):
    TABLES[mutable_table]["revision"] = "int"
