from pathlib import Path

import pytest
from jsonschema import Draft7Validator, ValidationError

from neuroconv.tools.yaml_conversion_specification._yaml_conversion_specification import (
    _validate_conversion_specification,
)
from neuroconv.utils import load_dict_from_file


def test_yaml_specification_schema():
    schema = load_dict_from_file(
        file_path=Path(__file__).parent.parent.parent
        / "src"
        / "neuroconv"
        / "schemas"
        / "yaml_conversion_specification_schema.json"
    )
    Draft7Validator.check_schema(schema=schema)


@pytest.mark.parametrize("scope", ["global", "experiment", "session"])
def test_yaml_metadata_sections_match_converter(scope):
    metadata = {
        "NWBFile": {},
        "Devices": {"probe": {"name": "Probe"}},
        "DeviceModels": {"m": {"name": "Model", "manufacturer": "ACME"}},
        "ExternalResources": {},
        "TimeIntervals": {"trials": {"table_name": "trials", "table_description": "Two trials"}},
    }
    session = {"source_data": {}}
    experiment = {"sessions": [session]}
    specification = {"data_interfaces": {}, "experiments": {"exp": experiment}}
    target = {"global": specification, "experiment": experiment, "session": session}[scope]
    target["metadata"] = metadata
    _validate_conversion_specification(specification)


@pytest.mark.parametrize("key", ["Devices", "DeviceModels", "ExternalResources", "TimeIntervals", "Typo"])
def test_yaml_metadata_still_rejects_invalid_sections(key):
    specification = {
        "experiments": {"exp": {"sessions": [{"source_data": {}}]}},
        "metadata": {"NWBFile": {}, key: "not a metadata object"},
    }
    with pytest.raises(ValidationError):
        _validate_conversion_specification(specification)
