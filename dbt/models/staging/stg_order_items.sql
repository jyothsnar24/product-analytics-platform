with source as (
    select * from {{ source('olist', 'raw_items') }}
)

select
    order_id,
    order_item_id,
    product_id,
    seller_id,
    shipping_limit_date::timestamp as shipping_limit_at,
    price,
    freight_value,
    _loaded_at
from source
