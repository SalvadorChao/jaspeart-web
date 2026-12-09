from __future__ import annotations

import os
from dataclasses import dataclass

import psycopg
from psycopg.conninfo import conninfo_to_dict

from . import CatalogError


@dataclass(frozen=True)
class Settings:
    dw_database_url: str
    ecommerce_database_url: str
    ecommerce_environment: str | None = None


def load_settings() -> Settings:
    values = {}
    for key in ("DW_DATABASE_URL", "ECOMMERCE_DATABASE_URL"):
        value = os.getenv(key)
        if not value or not value.strip():
            raise CatalogError(f"Missing environment variable: {key}")
        try:
            values[key] = conninfo_to_dict(value)
        except psycopg.Error:
            raise CatalogError(f"Invalid PostgreSQL connection configuration: {key}") from None

    if values["DW_DATABASE_URL"] == values["ECOMMERCE_DATABASE_URL"]:
        raise CatalogError("DW and Ecommerce must use separate databases")
    return Settings(
        os.environ["DW_DATABASE_URL"], os.environ["ECOMMERCE_DATABASE_URL"], os.getenv("ECOMMERCE_ENV")
    )


_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
PREVIEW_DATABASES = {"development": "jaspeart_ecommerce", "test": "jaspeart_ecommerce_test"}


def preview_environment(settings: Settings) -> str:
    environment = settings.ecommerce_environment
    if environment not in PREVIEW_DATABASES:
        raise CatalogError("PREVIEW requires explicit ECOMMERCE_ENV=development or test")
    try:
        target = conninfo_to_dict(settings.ecommerce_database_url)
        port = int(target["port"])
    except (psycopg.Error, KeyError, ValueError):
        raise CatalogError("PREVIEW requires an explicit local Ecommerce host, port and database") from None
    if (
        target.get("service")
        or target.get("host") not in _LOCAL_HOSTS
        or ("hostaddr" in target and target["hostaddr"] not in _LOCAL_HOSTS)
        or target.get("dbname") != PREVIEW_DATABASES[environment]
        or not 1 <= port <= 65535
        or (environment == "development") != (port == 5432)
    ):
        raise CatalogError("PREVIEW destination does not match the permitted local Ecommerce environment")
    return environment
