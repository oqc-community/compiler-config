# SPDX-License-Identifier: BSD-3-Clause
# Copyright (c) 2026 Oxford Quantum Circuits Ltd
"""Pydantic task settings for compilation and execution, with builtin JSON values."""

import json
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator


class TaskConfig(BaseModel):
    """Validate and serialise task settings at the API boundary.

    All fields can be omitted. Apart from the schema version, omitted fields and
    explicit ``None`` values defer to the system default, resolved when QAT seeds
    the module. Validation checks field values only. QAT checks target-specific
    limits and supported methods. Legacy pipelines keep using ``CompilerConfig``.

    Use ``model_dump_json`` and ``model_validate_json`` for JSON round-tripping
    without custom type wrappers.

    Attributes:
        schema_version: JSON schema version in ``major.minor`` form. This model
            only accepts ``"1.0"`` and uses it when the field is omitted. Breaking
            changes to field names or meaning increment the major version. New
            optional settings increment the minor version. Validation fixes do not
            change the schema version. QAT carries this value into
            ``task.schema_version`` and checks pipeline compatibility.
        shots: Positive integer shot count, or ``None`` by default. Booleans,
            strings and floating-point values are rejected. This model imposes no
            upper bound on the shot count.
        post_selection: Whether to enable post-selection, or ``None`` by default.
            ``False`` explicitly disables it.
        error_mitigation: Method name containing a non-whitespace character, or
            ``None`` by default. QAT checks whether the method is supported.
        metadata: Runtime metadata with string keys and JSON values, or ``None`` by
            default. Nested objects, arrays and nulls are supported. Non-finite
            numbers and non-JSON Python values are rejected.

    Raises:
        pydantic.ValidationError: An unknown field, wrong type, non-positive shot
            count, blank method name, invalid metadata or unsupported version is given.
    """

    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)

    schema_version: Literal["1.0"] = "1.0"
    shots: Annotated[int, Field(gt=0)] | None = None
    post_selection: bool | None = None
    error_mitigation: Annotated[str, Field(pattern=r"\S")] | None = None
    metadata: dict[str, JsonValue] | None = None

    @field_validator("metadata")
    @classmethod
    def _validate_metadata(
        cls, metadata: dict[str, JsonValue] | None
    ) -> dict[str, JsonValue] | None:
        """Reject non-finite numbers that JsonValue can accept when decoding JSON."""
        if metadata is not None:
            json.dumps(metadata, allow_nan=False)
        return metadata
