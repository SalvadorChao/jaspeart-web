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
    return Settings(os.environ["DW_DATABASE_URL"], os.environ["ECOMMERCE_DATABASE_URL"])
