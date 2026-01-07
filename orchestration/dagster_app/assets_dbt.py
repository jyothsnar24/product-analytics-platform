import os
from dagster import AssetExecutionContext
from dagster_dbt import dbt_assets, DbtCliResource, DagsterDbtTranslator
from .resources import DBT_PROJECT_DIR

# Custom translator to match dbt model names to asset keys
class CustomDagsterDbtTranslator(DagsterDbtTranslator):
    pass

@dbt_assets(
    manifest=os.path.join(DBT_PROJECT_DIR, "target", "manifest.json"),
    dagster_dbt_translator=CustomDagsterDbtTranslator()
)
def dbt_analytics(context: AssetExecutionContext, dbt: DbtCliResource):
    yield from dbt.cli(["build"], context=context).stream()
