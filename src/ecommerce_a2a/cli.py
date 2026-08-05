import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent
(str(SRC_DIR) in sys.path) or sys.path.insert(0, str(SRC_DIR))

from ecommerce_a2a.config import AppSettings
from ecommerce_a2a.pipeline import InvestigationPipeline


def main() -> None:
    settings = AppSettings.from_env()
    output_paths = InvestigationPipeline.from_settings(settings).run()
    print(f"Completed {len(output_paths)} cases in {settings.output_dir}")



