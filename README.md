# E-Commerce Batch Pipeline

> **Project in development.** For now the database environment is ready.

## Goal

Build a data pipeline that simulates an online electronics store in Mexico which consists
of generating daily CSV files (of customers, products and sales), cleaning and loading
them to a data warehouse in PostgreSQL with a star schema, orchestrated with Apache
Airflow. The final result will be an aggregated table that answers business questions like
"sales by region and month".

**Stack:**
- Python
- Faker
- Apache Airflow 
- PostgreSQL 16
- Docker

## Project Status

- [x] PostgreSQL 16 in Docker Compose, with healthcheck and persistent data
- [ ] Data generator with Faker
- [ ] Star schema (`fact_sales`, `dim_customer`, `dim_product`, `dim_date`)
- [ ] Validation and cleaning of the CSV
- [ ] Idempotent and transactional load
- [ ] Aggregated table of sales by region and month
- [ ] Orchestration with Airflow

## Requirements

- Docker Desktop with Docker Compose v2
- Git

## How to run it

1. Clone the repository and go to the folder:

   ```bash
   git clone https://github.com/sammmcm/Pipeline-de-E-Commerce.git
   cd Pipeline-de-E-Commerce
   ```

2. Create your configuration file from the template `.env.example` and edit it by setting
   your own values (user, password and database name):

   ```bash
   cp .env.example .env
   ```

3. Start the database:

   ```bash
   docker compose up -d
   ```

4. Verify it's ready (the `STATUS` column should show `healthy`):

   ```bash
   docker compose ps
   ```

5. (Optional) Connect to the database:

   ```bash
   docker compose exec postgres psql -U <POSTGRES_USER> -d <POSTGRES_DB>
   ```

From your machine the database is available on `localhost:5433`.

## Stop and restart

```bash
docker compose down       # stops the containers and keeps the data
docker compose down -v    # stops and DELETES the volumes/data
```

## Troubleshooting

- **`ports are not available`:** the port 5433 of your machine is already in use, it is
fixed by changing the number after `127.0.0.1:` in the file `docker-compose.yml`.
- **I changed the credentials and it doesn't work:** Postgres only reads those variables
when the volume is empty, just delete the volume with `docker compose down -v` to start
from scratch.