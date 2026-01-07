with orders as (
    select * from {{ ref('stg_orders') }}
)

select
    order_id,
    customer_id,
    order_status,
    order_purchase_at,
    order_approved_at,
    order_delivered_carrier_at,
    order_delivered_customer_at,
    order_estimated_delivery_at,
    -- Derived metrics
    order_purchase_at::date as order_date,
    (order_delivered_customer_at - order_purchase_at) as delivery_time_interval,
    case 
        when order_delivered_customer_at > order_estimated_delivery_at then true 
        else false 
    end as is_late_delivery
from orders
