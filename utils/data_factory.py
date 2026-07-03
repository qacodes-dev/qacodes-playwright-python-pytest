"""Builds valid user and order dicts for test data.

Emails carry a timestamp (and PID) so parallel xdist workers never collide on
shared, unique-constrained data.
"""
from __future__ import annotations

import os
import time


def _unique_suffix() -> str:
    # Millisecond timestamp + worker PID keeps values unique across xdist workers.
    return f"{int(time.time() * 1000)}-{os.getpid()}"


def build_user(username: str = "standard_user", password: str = "secret_sauce") -> dict:
    suffix = _unique_suffix()
    return {
        "username": username,
        "password": password,
        "email": f"qa+{suffix}@qa.codes",
        "first_name": "QA",
        "last_name": "Codes",
    }


def build_order(items: list[str] | None = None) -> dict:
    suffix = _unique_suffix()
    return {
        "email": f"order+{suffix}@qa.codes",
        "first_name": "QA",
        "last_name": "Codes",
        "postal_code": "94107",
        "items": items or ["sauce-labs-backpack"],
    }
