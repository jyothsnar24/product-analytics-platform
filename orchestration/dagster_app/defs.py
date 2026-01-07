from dagster import Definitions, load_assets_from_modules

from . import assets_python, assets_dbt
from .resources import dbt_resource
from .jobs import full_refresh_job, dbt_only_job
from .schedules import daily_refresh_schedule

all_assets = load_assets_from_modules([assets_python, assets_dbt])

defs = Definitions(
    assets=all_assets,
    jobs=[full_refresh_job, dbt_only_job],
    schedules=[daily_refresh_schedule],
    resources={
        "dbt": dbt_resource,
    },
)
