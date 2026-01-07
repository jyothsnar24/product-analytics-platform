with products as (
    select * from {{ ref('stg_products') }}
),
translations as (
    select * from {{ ref('stg_product_category_translation') }}
)

select
    p.product_id,
    p.product_category_name as category_name_pt,
    coalesce(t.product_category_name_english, 'N/A') as category_name,
    p.product_photos_qty,
    p.product_weight_g,
    p.product_length_cm,
    p.product_height_cm,
    p.product_width_cm
from products p
left join translations t on p.product_category_name = t.product_category_name
