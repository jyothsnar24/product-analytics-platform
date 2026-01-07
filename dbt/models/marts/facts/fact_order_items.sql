with items as (
    select * from {{ ref('stg_order_items') }}
),
orders as (
    select order_id, order_purchase_at from {{ ref('stg_orders') }}
)

select
    i.order_id,
    i.order_item_id,
    i.product_id,
    i.seller_id,
    o.order_purchase_at,
    i.price,
    i.freight_value,
    (i.price + i.freight_value) as total_value
from items i
left join orders o on i.order_id = o.order_id
