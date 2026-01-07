with customer_cohorts as (
    select
        customer_id,
        min(date_trunc('month', order_purchase_at))::date as cohort_month
    from {{ ref('fact_orders') }}
    group by 1
),
order_activities as (
    select
        o.customer_id,
        date_trunc('month', o.order_purchase_at)::date as activity_month
    from {{ ref('fact_orders') }} o
    group by 1, 2
)

select
    c.cohort_month,
    a.activity_month,
    -- Months since specific cohort month (0 = same month)
    (extract(year from age(a.activity_month, c.cohort_month)) * 12 + 
     extract(month from age(a.activity_month, c.cohort_month)))::int as months_since_cohort,
    
    count(distinct c.customer_id) as cohort_size,
    count(distinct a.customer_id) as retained_customers,
    
    (count(distinct a.customer_id)::float / count(distinct c.customer_id)::float) as retention_rate

from customer_cohorts c
join order_activities a on c.customer_id = a.customer_id
where a.activity_month >= c.cohort_month
group by 1, 2, 3
order by 1, 3
