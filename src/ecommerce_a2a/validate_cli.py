"""Offline schema and filename validation for an already generated batch."""

import json
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, TypeAdapter

from ecommerce_a2a.config import EXPECTED_CASE_COUNT, PROJECT_ROOT
from ecommerce_a2a.schemas import CaseOutput


OutputBatch = Annotated[
    tuple[CaseOutput, ...],
    Field(min_length=EXPECTED_CASE_COUNT, max_length=EXPECTED_CASE_COUNT),
]
OUTPUT_BATCH_ADAPTER = TypeAdapter(OutputBatch)
TRUE_ADAPTER = TypeAdapter(Literal[True])


def validate_output_directory(output_dir: Path) -> tuple[CaseOutput, ...]:
    paths = tuple(sorted(output_dir.glob("EC_*.json")))
    payloads = tuple(map(lambda path: json.loads(path.read_text(encoding="utf-8")), paths))
    outputs = OUTPUT_BATCH_ADAPTER.validate_python(payloads)
    expected_names = tuple(map(lambda index: f"EC_{index:03d}.json", range(1, 51)))
    actual_names = tuple(map(lambda path: path.name, paths))
    expected_case_ids = tuple(map(lambda name: name.removesuffix(".json"), expected_names))
    actual_case_ids = tuple(map(lambda output: output.case_id, outputs))
    TRUE_ADAPTER.validate_python(actual_names == expected_names)
    TRUE_ADAPTER.validate_python(actual_case_ids == expected_case_ids)
    return outputs


def main() -> None:
    outputs = validate_output_directory(PROJECT_ROOT / "output")
    print(f"Validated {len(outputs)} output files")


