with orders as (
    select * from {{ ref('fact_orders') }}
),
items as (
    select * from {{ ref('fact_order_items') }}
),
order_customers as (
    -- Get first purchase date per customer to determine "new" vs "returning"
    select
        customer_id,
        min(order_purchase_at) as first_purchase_at
    from orders
    group by 1
)

select
    date_trunc('day', o.order_purchase_at)::date as metric_date,
    
    -- Orders Metrics
    count(distinct o.order_id) as total_orders,
    count(distinct case when o.order_status = 'delivered' then o.order_id end) as delivered_orders,
    count(distinct case when o.order_status = 'canceled' then o.order_id end) as canceled_orders,
    
    -- Financials (Gross Revenue from items)
    coalesce(sum(i.total_value), 0) as gross_revenue,
    coalesce(sum(i.price), 0) as item_revenue,
    coalesce(sum(i.freight_value), 0) as total_freight,
    
    -- AOV
    case 
        when count(distinct o.order_id) > 0 
        then coalesce(sum(i.total_value), 0) / count(distinct o.order_id)
        else 0 
    end as avg_order_value,

    -- Customer Metrics
    count(distinct case when o.order_purchase_at = oc.first_purchase_at then o.customer_id end) as new_customers,
    count(distinct case when o.order_purchase_at > oc.first_purchase_at then o.customer_id end) as returning_customers,

    -- Performance
    count(distinct case when o.order_status = 'approved' then o.order_id end)::float / nullif(count(distinct o.order_id),0) as payment_approved_rate,
    
    count(distinct case when o.is_late_delivery = false and o.order_status = 'delivered' then o.order_id end)::float / nullif(count(distinct case when o.order_status = 'delivered' then o.order_id end),0) as delivery_sla_hit_rate

from orders o
left join items i on o.order_id = i.order_id
left join order_customers oc on o.customer_id = oc.customer_id
group by 1
order by 1 desc
