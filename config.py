"""Central configuration for the course.

Non-secret defaults (dataset / model names) can be overridden with environment
variables or a local `.env` file. Secrets (TurboML URL + API key) are read from
the same places and are *never* committed.

Settings are loaded lazily via `get_config()` so that importing a module
(e.g. in tests or `make smoke`) does not require credentials.
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    transactions_dataset_name: str = "qs_transactions"
    labels_dataset_name: str = "qs_transaction_labels"
    model_name: str = "fraud_detection_model"

    # secrets (required)
    turboml_backend_url: str
    turboml_api_key: str


@lru_cache(maxsize=1)
def get_config() -> Config:
    """Load and cache the settings. Raises a validation error if secrets are missing."""
    return Config()
