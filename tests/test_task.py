# SPDX-License-Identifier: BSD-3-Clause
# Copyright (c) 2026 Oxford Quantum Circuits Ltd
import json

import pytest
from pydantic import ValidationError

from compiler_config.task import TaskConfig, TaskConfigV1_0, parse_task_config_json


@pytest.mark.parametrize(
    "settings",
    [
        {},
        {"shots": None, "post_selection": None, "error_mitigation": None},
        {"shots": 1},
        {"shots": 10**12},
        {"shots": 2**63 - 1},
        {"post_selection": False},
        {"post_selection": True},
        {"error_mitigation": "readout"},
        {"error_mitigation": "custom-method"},
        {
            "schema_version": "1.0",
            "shots": 1000,
            "post_selection": False,
            "error_mitigation": "readout",
        },
    ],
)
def test_task_json_round_trip_preserves_settings(settings):
    task_config = TaskConfig(**settings)

    settings_json = task_config.model_dump_json()
    serialised_settings = json.loads(settings_json)

    assert serialised_settings == {
        "schema_version": "1.0",
        "shots": None,
        "post_selection": None,
        "error_mitigation": None,
        **settings,
    }
    assert TaskConfig.model_validate_json(settings_json) == task_config
    assert TaskConfig.model_validate_json(json.dumps(settings)) == task_config
    assert parse_task_config_json(settings_json) == task_config


@pytest.mark.parametrize(
    "payload",
    [
        '{"shots": 1000}',
        b'{"schema_version": "1.0", "shots": 1000}',
        bytearray(b'{"schema_version": "1.0", "shots": 1000}'),
    ],
)
def test_task_parser_selects_v1_0(payload):
    settings = parse_task_config_json(payload)

    assert isinstance(settings, TaskConfigV1_0)
    assert settings == TaskConfig(shots=1000)


@pytest.mark.parametrize(
    "payload, message",
    [
        ('{"schema_version": "1.1"}', "union_tag_invalid"),
        ('{"schema_version": "2.0"}', "union_tag_invalid"),
        ('{"schema_version": null}', "union_tag_invalid"),
        ('{"shots": "1000"}', "shots"),
        ('{"schema_version": "1.0", "repeats": 1000}', "repeats"),
        ('{"metadata": {}}', "metadata"),
        ('{"shots": 9223372036854775808}', "shots"),
        ("[]", "model_attributes_type"),
        ("{", "json_invalid"),
    ],
)
def test_task_parser_rejects_invalid_payloads(payload, message):
    with pytest.raises(ValidationError, match=message):
        parse_task_config_json(payload)


@pytest.mark.parametrize(
    "settings, field",
    [
        ({"shots": 0}, "shots"),
        ({"shots": -1}, "shots"),
        ({"shots": True}, "shots"),
        ({"shots": False}, "shots"),
        ({"shots": 1.0}, "shots"),
        ({"shots": 1.5}, "shots"),
        ({"shots": "1000"}, "shots"),
        ({"shots": 2**63}, "shots"),
        ({"post_selection": 1}, "post_selection"),
        ({"post_selection": 0}, "post_selection"),
        ({"post_selection": "false"}, "post_selection"),
        ({"error_mitigation": ""}, "error_mitigation"),
        ({"error_mitigation": " \t"}, "error_mitigation"),
        ({"error_mitigation": True}, "error_mitigation"),
        ({"metadata": {}}, "metadata"),
        ({"metadata": None}, "metadata"),
        ({"schema_version": None}, "schema_version"),
        ({"schema_version": 1.0}, "schema_version"),
        ({"schema_version": ""}, "schema_version"),
        ({"schema_version": "1"}, "schema_version"),
        ({"schema_version": "1.0.0"}, "schema_version"),
        ({"schema_version": "-1.0"}, "schema_version"),
        ({"schema_version": "1.x"}, "schema_version"),
        ({"schema_version": "1.0\n"}, "schema_version"),
        ({"schema_version": " 1.0"}, "schema_version"),
        ({"schema_version": "1.0 "}, "schema_version"),
        ({"schema_version": "1.1"}, "schema_version"),
        ({"schema_version": "2.0"}, "schema_version"),
        ({"repeats": 1000}, "repeats"),
        ({"pipeline": "default"}, "pipeline"),
    ],
)
def test_invalid_task_settings_are_rejected_in_python_and_json(settings, field):
    with pytest.raises(ValidationError, match=field):
        TaskConfig(**settings)

    with pytest.raises(ValidationError, match=field):
        TaskConfig.model_validate_json(json.dumps(settings))


@pytest.mark.parametrize(
    "field, invalid_value",
    [
        ("shots", -3),
        ("shots", 0),
        ("shots", 2**63),
        ("shots", True),
        ("shots", "5"),
        ("schema_version", "9.9"),
        ("post_selection", "false"),
        ("error_mitigation", ""),
        ("metadata", {}),
    ],
)
def test_invalid_assignment_preserves_valid_settings(field, invalid_value):
    task_config = TaskConfig(shots=5)
    original_json = task_config.model_dump_json()

    with pytest.raises(ValidationError, match=field):
        setattr(task_config, field, invalid_value)

    assert task_config.model_dump_json() == original_json
    assert parse_task_config_json(original_json) == task_config


@pytest.mark.parametrize(
    "field, valid_value",
    [
        ("shots", 1),
        ("shots", 2**63 - 1),
        ("shots", None),
        ("schema_version", "1.0"),
        ("post_selection", False),
        ("post_selection", True),
        ("post_selection", None),
        ("error_mitigation", "readout"),
        ("error_mitigation", None),
    ],
)
def test_valid_assignment_round_trips(field, valid_value):
    task_config = TaskConfig(shots=5)

    setattr(task_config, field, valid_value)

    assert getattr(task_config, field) == valid_value
    assert parse_task_config_json(task_config.model_dump_json()) == task_config
