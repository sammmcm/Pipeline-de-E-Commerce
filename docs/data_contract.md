# Data Contract
The total dataset covers one year (365 days) of sales, starting with 5,000 customers and
500 products. Daily volume is expected to be between 1,200 and 2,000 sales per day (peaks
of up to 6,000) with 1 to 4 products per sale, that gives between 1,200 and 8,000 rows of
sales per day (in a peak it would reach up to 24,000 rows). Each day also includes 50-70
new and 30-40 modified customers, plus 5-10 new and 25-35 modified products.

## Customers
Path and name of the CSVs: `data/raw/customers/customers_YYYY-MM-DD.csv`

| column       | type    | meaning                    |
| ------------ | ------- | -------------------------- |
| customer_id  | int     | customer identifier        |
| name         | varchar | customer's name            |
| email        | varchar | customer's email           |
| phone_number | varchar | customer's phone number    |
| birth_date   | date    | customer's birth date      |
| city         | varchar | customer's shipping city  |
| state        | varchar | customer's shipping state |

## Products
Path and name of the CSVs: `data/raw/products/products_YYYY-MM-DD.csv`

| column      | type    | meaning               |
| ----------- | ------- | --------------------- |
| product_id  | int     | product identifier    |
| name        | varchar | product's name        |
| price       | decimal | product's price       |
| description | text    | product's description |
| stock       | int     | product's stock       |

## Sales
Path and name of the CSVs: `data/raw/sales/sales_YYYY-MM-DD.csv`

| column         | type    | meaning                             |
| -------------- | ------- | ----------------------------------- |
| sale_id        | bigint  | sale identifier                     |
| customer_id    | int     | reference to customers.customer_id  |
| product_id     | int     | reference to products.product_id    |
| sale_date      | date    | date the sale was made              |
| unit_price     | decimal | unit price of the purchased product |
| quantity       | int     | quantity of the purchased product   |
| shipping_city  | varchar | shipping city of the sale          |
| shipping_state | varchar | shipping state of the sale         |

Each row represents one product within a sale. Composite primary key: `(sale_id,
product_id)`.

## Rules
- The `sale_id` is calculated as `sale_id = date (YYYYMMDD) x 10,000 + daily_counter`,
  and it fails if the counter exceeds 9,999.
- `sale_date` matches the date in the filename.
- Each `product_id` appears only once per `sale_id`.