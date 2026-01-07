import os
from dagster_dbt import DbtCliResource

# dbt project root logic
# If running in container, path might be slightly different than local
# We assume the standard structure
DBT_PROJECT_DIR = os.getenv("DBT_PROJECT_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "dbt"))

dbt_resource = DbtCliResource(
    project_dir=DBT_PROJECT_DIR,
)
