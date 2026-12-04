"""Configuration is supplied solely by the deployment environment."""
import os
from dataclasses import dataclass
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Config:
    endpoint: str
    project: str
    database: str
    key: str
    origin: str

    @classmethod
    def load(cls):
        return cls(*(os.getenv(k, "").strip().rstrip("/") for k in
                     ("APPWRITE_ENDPOINT", "APPWRITE_PROJECT_ID", "APPWRITE_DATABASE_ID",
                      "APPWRITE_API_KEY", "WEB_APP_ORIGIN")))

    def ready(self):
        return all((self.project, self.database, self.key, self.origin,
                    urlsplit(self.endpoint).scheme == "https", self.endpoint.endswith("/v1")))
