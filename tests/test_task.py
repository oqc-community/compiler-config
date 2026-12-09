# SPDX-License-Identifier: BSD-3-Clause
# Copyright (c) 2026 Oxford Quantum Circuits Ltd
import json
from datetime import datetime

import pytest
from pydantic import ValidationError

from compiler_config.task import TaskConfig, TaskConfigV1_0, parse_task_config_json


@pytest.mark.parametrize(
    "settings",
    [
        {},
        {"shots": None, "post_selection": None, "error_mitigation": None, "metadata": None},
        {"shots": 1},
        {"shots": 10**12},
        {"post_selection": False},
        {"post_selection": True},
        {"error_mitigation": "readout"},
        {"error_mitigation": "custom-method"},
        {"metadata": {}},
        {
            "schema_version": "1.0",
            "shots": 1000,
            "post_selection": False,
            "error_mitigation": "readout",
            "metadata": {
                "name": "experiment",
                "nested": {"values": [None, True, 7, 0.25, "result"]},
            },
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
        "metadata": None,
        **settings,
    }
    assert TaskConfig.model_validate_json(settings_json) == task_config
    assert TaskConfig.model_validate_json(json.dumps(settings)) == task_config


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
        ('{"metadata": {"value": NaN}}', "metadata"),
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
        ({"post_selection": 1}, "post_selection"),
        ({"post_selection": 0}, "post_selection"),
        ({"post_selection": "false"}, "post_selection"),
        ({"error_mitigation": ""}, "error_mitigation"),
        ({"error_mitigation": " \t"}, "error_mitigation"),
        ({"error_mitigation": True}, "error_mitigation"),
        ({"metadata": []}, "metadata"),
        ({"metadata": {"value": float("nan")}}, "metadata"),
        ({"metadata": {"nested": [float("inf")]}}, "metadata"),
        ({"metadata": {"nested": {"value": -float("inf")}}}, "metadata"),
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
    "metadata",
    [
        {1: "not a string key"},
        {"nested": {1: "not a string key"}},
        {"created": datetime(2026, 1, 1)},
        {"nested": {"value": object()}},
        {"values": (1, 2)},
    ],
)
def test_metadata_rejects_non_json_python_values(metadata):
    with pytest.raises(ValidationError, match="metadata"):
        TaskConfig(metadata=metadata)


@pytest.mark.parametrize(
    "json_value",
    [None, True, False, 1, 1.0, "1", "\u03b1\n", [], {}, [{"nested": [1.0, 1]}]],
)
def test_metadata_json_value_types_survive_round_trip(json_value):
    metadata = {"value": json_value}
    task_config = TaskConfig(metadata=metadata)

    restored_settings = TaskConfig.model_validate_json(task_config.model_dump_json())

    assert json.dumps(restored_settings.metadata, sort_keys=True) == json.dumps(
        metadata, sort_keys=True
    )


@pytest.mark.parametrize("number", ["NaN", "Infinity", "-Infinity", "1e400", "-1e400"])
def test_metadata_rejects_non_finite_json_numbers(number):
    with pytest.raises(ValidationError, match="metadata"):
        TaskConfig.model_validate_json('{"metadata": {"nested": [' + number + "]}}")
