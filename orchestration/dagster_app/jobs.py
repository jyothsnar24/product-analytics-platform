from dagster import define_asset_job, AssetSelection

# Job that runs everything
full_refresh_job = define_asset_job(
    name="full_refresh_job",
    selection=AssetSelection.all()
)

# Job that runs only dbt
dbt_only_job = define_asset_job(
    name="dbt_only_job",
    selection=AssetSelection.assets(["dbt_analytics"])
)
