with date_spine as (
  select
    min(order_purchase_at)::date as start_date,
    max(order_purchase_at)::date as end_date
  from {{ ref('stg_orders') }}
),
dates as (
  select
    generate_series(start_date, end_date, '1 day'::interval)::date as date_day
  from date_spine
)
select
  date_day,
  extract(year from date_day)::int as year,
  extract(month from date_day)::int as month,
  extract(day from date_day)::int as day,
  extract(isodow from date_day)::int as day_of_week,
  to_char(date_day, 'Day') as day_name,
  to_char(date_day, 'Month') as month_name,
  to_char(date_day, 'Q') as quarter
from dates
