import argparse
import subprocess
import webbrowser
import sys
from pathlib import Path

from crm_erp_pipeline.core.database import get_engine
from crm_erp_pipeline.core.logger import setup_logger
from crm_erp_pipeline.core.ids import RunIDGenerator

logger = setup_logger("pipeline")


# ================================
# Main Pipeline Execution
# ===============================

FILE_PATHS: list[Path] = [
    Path("sql/bronze/create_bronze_table.sql"),
    Path("sql/silver/silver_layer_table.sql"),
    Path("sql/bootstrap/ingestion_log.sql"),
]

ACTIONS: list[tuple[str, str]] = [
    ("run_pipeline", "Run the entire data pipeline (bronze, silver, gold)."),
    ("run_bronze", "Run only the bronze layer of the data pipeline."),
    ("run_silver", "Run only the silver layer of the data pipeline."),
    ("run_gold", "Run only the gold layer of the data pipeline."),
    ("run_dashboard", "Run only the dashboard layer of the data pipeline."),
    ("run_tests", "Run the test suite for the data pipeline."),
]


class PipelineOrchestrator:
    def __init__(self, args):
        self.args = args
        self.engine = get_engine()

    def _run_bronze(self):
        from crm_erp_pipeline.bronze.load_bronze import run_bronze_pipeline

        run_bronze_pipeline()

    def _run_silver(self):
        from crm_erp_pipeline.silver.silver_pipeline import run_silver_pipeline

        run_silver_pipeline()

    def _run_gold(self):
        from crm_erp_pipeline.gold.gold_pipeline import run_gold_pipeline

        run_gold_pipeline()

    def _run_dashboard(self):
        webbrowser.open("http://localhost:8000")
        subprocess.run(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "crm_erp_pipeline.dashboard.app:app",
                "--reload",
                "--host",
                "127.0.0.1",
                "--port",
                "8000",
            ],
            check=True,
        )

    def _execute_sql_files(self):
        from crm_erp_pipeline.core.schema_manager import execute_sql_file

        for file_path in FILE_PATHS:
            execute_sql_file(self.engine, str(file_path))

    def _run_tests(self):
        subprocess.run([sys.executable, "-m", "pytest", "tests"], check=True)

    def _run_pipeline(self):
        self._execute_sql_files()
        self._run_bronze()
        self._run_silver()
        self._run_gold()

    def _dispatch(self):

        handlers = {
            "run_pipeline": self._run_pipeline,
            "run_bronze": self._run_bronze,
            "run_silver": self._run_silver,
            "run_gold": self._run_gold,
            "run_dashboard": self._run_dashboard,
            "run_tests": self._run_tests,
        }

        for arg, handler in handlers.items():
            if getattr(self.args, arg):
                handler()
                break

    def run_id(self) -> str:
        return RunIDGenerator.stage_id("main_pipeline")

    def run(self):
        logger.info("Pipeline start with run_id: %s", self.run_id())

        try:
            if self.engine is None:
                logger.error("Pipeline aborted due to database connection failure.")
                return

            self._dispatch()
        except Exception as e:
            logger.error(f"Pipeline execution failed: {e}")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the data pipeline.")
    group = parser.add_mutually_exclusive_group(required=True)

    for flag, description in ACTIONS:
        group.add_argument(
            f"--{flag.replace('_', '-')}", action="store_true", help=description
        )
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()
    PipelineOrchestrator(args).run()


if __name__ == "__main__":
    main()
