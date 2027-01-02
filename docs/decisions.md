# Data

## Historical data
- **Decision:** Generate 365 days of history of the store's sales.
- **Why:** It provides enough data so the aggregated table of monthly sales by region
  shows real trends and it is also used to test the behaviour of the backfill in Airflow.
- **Discarded alternatives:** Shorter periods such as 30 or 90 days (they are too few
  months to observe annual seasonality in the aggregated table and an insufficient volume
  to test historical loads realistically).

## Products per sale
- **Decision:** The sales have a maximum of 4 products.
- **Why:** Since it's an electronics store, customers normally don't buy many products,
  because it is expensive merchandise.
- **Discarded alternatives:** Maximum of more than 4 products (even though it is possible,
  it's something that rarely happens).

## Weighted distribution for products and quantities
- **Decision:** Use weighted selection for the number of products per sale (1-4 with
  weights 65/22/9/4) and for quantity per product (1-4 with weights 80/15/4/1).
- **Why:** In an electronics store, most sales consist of 1-2 products and one unit, so
  applying weights to product and quantity selection produces a realistic result.
- **Discarded alternatives:** Random selection without weights (it would generate a lot of
  sales with plenty of expensive products and unrealistic tickets).

## Shipping address in `sales`
- **Decision:** Copy the shipping address of the customer in the `sales` table at the
  moment of the purchase.
- **Why:** The customer can move to another house and for the aggregated table, the
  historical sales must not change region.
- **Discarded alternatives:** SCD Type 2 pattern (copying the data into the `sales` table
  is much simpler for the scope of this project), SCD Type 3 (the customer can move
  several times in a year and the original value is lost).

## Unit price in `sales`
- **Decision:** Copy the unit price of the purchased product in the `sales` table.
- **Why:** The product price can change, and historical sales must store the data from
  that moment, not the current one.
- **Discarded alternatives:** Querying directly from `dim_product` (it would overwrite the
  historical sale every time the product price changes), implementing SCD Type 2 (it
  solves it but it adds unnecessary complexity to the query).

## Generate `sale_id`
- **Decision:** Generate `sale_id` as `sale_id = date (YYYYMMDD) x 10,000 +
  daily_counter`.
- **Why:** Each ID is unique across days, reproducible and it doesn't depend on state
  files.
- **Discarded alternatives:** Random UUIDs (non-reproducible if a daily file is
  regenerated, and they're harder to read and to debug), consecutive global counter across
  days (it would need to maintain a state file to remember on what number it ended the day
  before).

## Deterministic entity IDs without state files
- **Decision:** Generate seeds per entity, ID and date (for modifications) using
  `hashlib.sha256` and calculate the `new_ids` of each day by summing in a deterministic
  way the number of new records from previous days.
- **Why:** It allows regenerating any given day in a reproducible way and without
  collisions between `customer_id` and `product_id`.
- **Discarded alternatives:** Saving a state file with the last generated ID (it breaks
  the independence between daily executions), using Python's `hash()` function (it changes
  between executions).

## Peak season sales spikes
- **Decision:** Apply realistic sales spikes (3,200 to 6,000 sales per day) in the data
  using peak season dates in Mexico as a reference (like Three Kings' Day, Mother's Day,
  Hot Sale, Buen Fin, etc.), and keeping from 1,200 to 2,000 sales on normal days.
- **Why:** It generates realistic and predictable annual seasonality for the monthly
  aggregated table by region.
- **Discarded alternatives:** Assigning a low random probability per day (generates
  scattered spikes without a clear seasonal pattern), spike dates of a single day (a peak
  season can last days, not only one).

# Dimensional Modeling

## `fact_sales` grain and design
- **Decision:** Define `fact_sales` with grain of 1 row per product in a sale, using
  `(sale_id, product_id)` as composite primary key, without saving `total_amount` and
  `sale_date` (which is replaced by `date_key`).
- **Why:** It allows calculating totals dynamically without inconsistencies or redundancy
  and leaves date attributes to `dim_date`.
- **Discarded alternatives:** Grain by full ticket (the detail of the product can be
  lost), saving `total_amount` in the table (is redundant and can cause inconsistencies),
  creating a `dim_sale` table (unnecesary because `sale_id` has no attributes of its own).

## SCD Type 1 in `dim_customer` and `dim_product`
- **Decision:** Make `dim_customer` and `dim_product` as SCD Type 1 dimensions
  (overwriting modified records/fields) with an audit column `updated_at`.
- **Why:** The important historical data for the analysis (`unit_price`, `shipping_city`,
  `shipping_state`) is already stored in `fact_sales` at the moment of the purchase, so
  there's no need to save the previous data.
- **Discarded alternatives:** SCD Type 2 (adds complexity in JOINs and in upserts/data
  loading without adding extra value for the current scope).

## `dim_date` with `date_key` and `full_date` 
- **Decision:** Create a calendar dimension `dim_date` with `date_key` (INT type with
  YYYYMMDD format) as primary key and `full_date` (DATE type) in addition to the calendary
  attributes (`year`, `quarter`, `month`, `month_name`, `day`, `day_of_week`, `day_name`,
  `is_weekend`, `year_month`).
- **Why:** `date_key` keeps the JOINs compact and quick, while `full_date` allows range
  filters, dates arithmetic and more.
- **Discarded alternatives:** Using only `date_key` (forces casting it to DATE every time
  you work with dates).