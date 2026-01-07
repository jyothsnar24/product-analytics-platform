with orders as (
    select * from {{ ref('fact_orders') }}
),
sellers as (
    select * from {{ ref('dim_sellers') }}
    -- Ideally we link via order_items, so let's join order_items too
),
items as (
    select * from {{ ref('fact_order_items') }}
),
joined as (
    select 
        o.order_id,
        o.is_late_delivery,
        o.delivery_time_interval,
        i.seller_id,
        s.seller_state,
        i.product_id
    from orders o
    join items i on o.order_id = i.order_id
    join sellers s on i.seller_id = s.seller_id
    where o.order_status = 'delivered' -- Only count delivered items for SLA
)

select
    seller_state,
    seller_id,
    
    count(distinct order_id) as total_delivered_orders,
    avg(extract(day from delivery_time_interval)) as avg_delivery_days,
    
    count(distinct case when is_late_delivery then order_id end) as late_orders,
    
    count(distinct case when is_late_delivery then order_id end)::float / count(distinct order_id) as late_rate

from joined
group by 1, 2
