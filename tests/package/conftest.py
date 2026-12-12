from __future__ import annotations

import json
from importlib.resources import files

import pytest
from jsonschema import Draft202012Validator


@pytest.fixture
def assert_report_matches_schema():
    def check(report: dict, schema_name: str) -> None:
        schema_resource = files("gyroidmcs.schemas").joinpath(schema_name)
        schema = json.loads(schema_resource.read_text(encoding="utf-8"))
        errors = list(Draft202012Validator(schema).iter_errors(report))
        assert not errors, "\\n".join(error.message for error in errors)

    return check
