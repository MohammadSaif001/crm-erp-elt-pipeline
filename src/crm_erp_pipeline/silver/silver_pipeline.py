from crm_erp_pipeline.core.logger import setup_logger
from crm_erp_pipeline.silver.crm.crm_customers import run_customers_pipeline
from crm_erp_pipeline.silver.crm.crm_products import run_products_pipeline
from crm_erp_pipeline.silver.crm.crm_sales import run_sales_pipeline
from crm_erp_pipeline.silver.erp.erp_customers import (
    run_category_pipeline,
    run_customer_pipeline,
    run_location_pipeline,
)
from crm_erp_pipeline.core.ids import RunIDGenerator

logger = setup_logger("silver_pipeline")


def get_stage_id() -> str:
    """
    Generate a unique stage ID for the current run of the pipeline.
    The stage ID is composed of the stage name, current UTC timestamp, and a random UUID.

    Returns:
        str: A unique stage ID string.
    """
    return RunIDGenerator.stage_id("silver")


def run_silver_pipeline() -> None:
    id = get_stage_id()

    logger.info("=" * 60)
    logger.info("[START] Starting Silver Layer Pipeline with Stage ID: %s", id)

    pipelines = [
        ("CRM Customers", lambda: run_customers_pipeline("crm_customers_info")),
        ("CRM Products", lambda: run_products_pipeline("crm_prd_info")),
        ("CRM Sales", lambda: run_sales_pipeline("crm_sales_details")),
        ("ERP Customers", run_customer_pipeline),
        ("ERP Locations", run_location_pipeline),
        ("ERP Categories", run_category_pipeline),
    ]

    succeeded, failed = 0, 0

    for name, pipeline_fn in pipelines:
        try:
            pipeline_fn()
            succeeded += 1
        except Exception as e:
            failed += 1
            logger.error(f"[ORCHESTRATOR] {name} pipeline failed: {e}")

    logger.info(
        f"Silver Layer Pipeline finished: "
        f"{succeeded} succeeded, {failed} failed out of {len(pipelines)}"
    )


if __name__ == "__main__":
    run_silver_pipeline()
