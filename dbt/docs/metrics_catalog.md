# Metrics Catalog

## Core KPIs (mart_kpis_daily)

| Metric | Definition | Logic |
| :--- | :--- | :--- |
| **Total Orders** | Count of unique orders placed on the given day. | `count(distinct order_id)` |
| **Delivered Orders** | Count of orders with status 'delivered'. | `order_status = 'delivered'` |
| **Gross Revenue** | Sum of total value (price + freight) for all items in orders placed that day. | `sum(price + freight_value)` |
| **Avg Order Value** | Gross Revenue / Total Orders. | `gross_revenue / total_orders` |
| **New Customers** | Count of customers making their very first purchase on this day. | `purchase_date = first_purchase_date` |
| **Returning Customers** | Count of customers making a purchase who have purchased before. | `purchase_date > first_purchase_date` |
| **Delivery SLA Hit Rate** | Percentage of delivered orders that arrived on or before the estimated date. | `1 - late_rate` |

## Retention (mart_retention_cohorts)

- **Cohort Month**: The month of a customer's first purchase.
- **Months Since Cohort**: Difference in months between the activity month and cohort month.
- **Retention Rate**: `retained_customers / cohort_size`.

## Delivery Performance (mart_delivery_sla)

- **Avg Delivery Days**: Average time from Purchase to Delivered to Customer.
- **Late Rate**: Percentage of orders delivered after the `order_estimated_delivery_date`.
