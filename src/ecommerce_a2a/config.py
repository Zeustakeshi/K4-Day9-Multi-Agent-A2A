"""Application constants and secret-safe runtime settings."""

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field, SecretStr, TypeAdapter
from typing import Annotated


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROVIDER_NAME = "OpenRouter"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
MODEL_NAME = "openrouter/free"
MODEL_PARAMETER_SIZE = "8B"
POLICY_VERSION = "EC_POLICY_V2"
TEMPERATURE = 0.6
TOP_P = 0.95
MAX_COMPLETION_TOKENS = 8_192
REQUEST_TIMEOUT_SECONDS = 120.0
EXPECTED_CASE_COUNT = 50
API_KEY_ADAPTER = TypeAdapter(Annotated[str, Field(min_length=1)])


@dataclass(frozen=True, slots=True)
class AppSettings:
    """All non-secret model settings stay in source; only the key comes from env."""

    project_root: Path
    api_key: SecretStr
    base_url: str = OPENROUTER_BASE_URL
    model_name: str = MODEL_NAME
    temperature: float = TEMPERATURE
    top_p: float = TOP_P
    max_completion_tokens: int = MAX_COMPLETION_TOKENS
    request_timeout_seconds: float = REQUEST_TIMEOUT_SECONDS

    @classmethod
    def from_env(cls, project_root: Path = PROJECT_ROOT) -> "AppSettings":
        load_dotenv(project_root / ".env", override=False)
        api_key = API_KEY_ADAPTER.validate_python(os.environ["OPENROUTER_API_KEY"])
        return cls(
            project_root=project_root,
            api_key=SecretStr(api_key),
        )

    @property
    def input_dir(self) -> Path:
        return self.project_root / "input"

    @property
    def data_dir(self) -> Path:
        return self.project_root / "data"

    @property
    def output_dir(self) -> Path:
        return self.project_root / "output"

    @property
    def trace_path(self) -> Path:
        return self.project_root / "logging" / "trace.jsonl"

    @property
    def metadata_path(self) -> Path:
        return self.project_root / "logging" / "metadata.json"
