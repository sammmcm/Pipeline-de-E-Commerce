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