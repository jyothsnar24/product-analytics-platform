from dagster import ScheduleDefinition
from .jobs import full_refresh_job

daily_refresh_schedule = ScheduleDefinition(
    job=full_refresh_job,
    cron_schedule="0 0 * * *",  # Daily at midnight
)
