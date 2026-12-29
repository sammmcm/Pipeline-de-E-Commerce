import argparse
import csv
import hashlib
import logging
import random
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

from faker import Faker

logger = logging.getLogger(__name__)

BASE_SEED = 42

INITIAL_CUSTOMERS = 5000
INITIAL_PRODUCTS = 500
NEW_CUSTOMERS_RANGE = (50, 70)
NEW_PRODUCTS_RANGE = (5, 10)
MODIFIED_CUSTOMERS_RANGE = (30, 40)
MODIFIED_PRODUCTS_RANGE = (25, 35)

PEAK_DATE_RANGE = (
    (1, 2, 5),  # Three Kings' Day
    (5, 7, 10),  # Mother's Day
    (5, 25, 31),  # Hot Sale
    (6, 15, 19),  # Father's Day
    (8, 10, 15),  # Back to School
    (11, 15, 18),  # Buen Fin
    (11, 27, 30),  # Black Friday
    (12, 18, 24),  # Christmas
)
NORMAL_SALES_RANGE = (1200, 2000)
PEAK_SALES_RANGE = (3200, 6000)

CUSTOMERS_COLUMNS = (
    "customer_id",
    "name",
    "email",
    "phone_number",
    "birth_date",
    "city",
    "state",
)
PRODUCTS_COLUMNS = ("product_id", "name", "price", "description", "stock")
SALES_COLUMNS = (
    "sale_id",
    "customer_id",
    "product_id",
    "sale_date",
    "unit_price",
    "quantity",
    "shipping_city",
    "shipping_state",
)

START_DATE = date(2026, 4, 20)

PRODUCT_CATALOG = {
    "TV": {
        "brands": (
            "LG",
            "Samsung",
            "Sony",
            "TCL",
            "Hisense",
            "Philips",
            "Panasonic",
            "Xiaomi",
        ),
        "min_price": 3000,
        "max_price": 450000,
    },
    "Laptop": {
        "brands": (
            "Apple",
            "Lenovo",
            "ASUS",
            "Dell",
            "HP",
            "Acer",
            "MSI",
            "Microsoft",
            "Samsung",
        ),
        "min_price": 5000,
        "max_price": 95000,
    },
    "Keyboard": {
        "brands": (
            "Logitech",
            "Apple",
            "Microsoft",
            "Razer",
            "Corsair",
            "SteelSeries",
            "Redragon",
        ),
        "min_price": 300,
        "max_price": 6500,
    },
    "Camera": {
        "brands": (
            "Canon",
            "Sony",
            "Nikon",
            "Fujifilm",
            "Panasonic",
            "Olympus",
            "Leica",
            "Hasselblad",
        ),
        "min_price": 8500,
        "max_price": 300000,
    },
    "Cellphone": {
        "brands": (
            "Samsung",
            "Motorola",
            "Apple",
            "Xiaomi",
            "OPPO",
            "Honor",
            "ZTE",
            "Huawei",
            "Vivo",
            "Realme",
        ),
        "min_price": 2000,
        "max_price": 40000,
    },
    "Phone Case": {
        "brands": ("Spigen", "Ringke", "ESR", "OtterBox", "Pelican", "Tech21", "UAG"),
        "min_price": 200,
        "max_price": 1800,
    },
    "Monitor": {
        "brands": (
            "LG",
            "Samsung",
            "ASUS",
            "MSI",
            "Acer",
            "Dell",
            "BenQ",
            "AOC",
            "Gigabyte",
        ),
        "min_price": 1800,
        "max_price": 60000,
    },
    "Wired Headphones": {
        "brands": (
            "Sony",
            "JBL",
            "Philips",
            "Apple",
            "Sennheiser",
            "Audio-Technica",
            "FiiO",
        ),
        "min_price": 200,
        "max_price": 30000,
    },
    "Bluetooth Headphones": {
        "brands": (
            "Sony",
            "Apple",
            "Bose",
            "Samsung",
            "Soundcore",
            "JBL",
            "Nothing",
            "Xiaomi",
        ),
        "min_price": 400,
        "max_price": 12000,
    },
    "Speaker": {
        "brands": ("JBL", "Sony", "Bose", "LG", "Marshall", "Sonos", "Marantz"),
        "min_price": 600,
        "max_price": 50000,
    },
    "Console": {
        "brands": ("Nintendo", "PlayStation", "Xbox"),
        "min_price": 4000,
        "max_price": 17500,
    },
}


def derive_seed(base_seed: int = BASE_SEED, *parts: object) -> int:
    key = ":".join([str(base_seed), *(str(p) for p in parts)])
    digest = hashlib.sha256(key.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def _daily_new_count(
    entity: str, day_index: int, new_range: tuple[int, int], base_seed: int = BASE_SEED
) -> int:
    rng = random.Random(derive_seed(base_seed, entity, "new_count", day_index))
    return rng.randint(new_range[0], new_range[1])


def get_daily_ids(
    entity: str,
    day_index: int,
    initial_count: int,
    new_range: tuple[int, int],
    modified_range: tuple[int, int],
    base_seed: int = BASE_SEED,
) -> tuple[list[int], list[int]]:
    if day_index < 0:
        raise ValueError("day_index must be >= 0")

    if day_index == 0:
        return list(range(1, initial_count + 1)), []

    existing_count = initial_count
    for prev_day in range(1, day_index):
        existing_count += _daily_new_count(entity, prev_day, new_range, base_seed)

    today_new = _daily_new_count(entity, day_index, new_range, base_seed)
    new_ids = list(range(existing_count + 1, existing_count + today_new + 1))

    rng_mod = random.Random(derive_seed(base_seed, entity, "modified", day_index))
    num_modified = rng_mod.randint(modified_range[0], modified_range[1])
    num_modified = min(num_modified, existing_count)
    modified_ids = sorted(rng_mod.sample(range(1, existing_count + 1), k=num_modified))

    return new_ids, modified_ids


def build_customer(
    fake: Faker,
    customer_id: int,
    base_seed: int = BASE_SEED,
    as_of_date: date | None = None,
) -> dict[str, Any]:
    if customer_id <= 0:
        raise ValueError("customer_id must be a positive integer")

    fake.seed_instance(derive_seed(base_seed, "customer", customer_id))
    name = fake.name()
    birth_date = fake.date_of_birth(minimum_age=18, maximum_age=100).isoformat()

    if as_of_date is not None:
        fake.seed_instance(
            derive_seed(base_seed, "customer", customer_id, as_of_date.isoformat())
        )

    return {
        "customer_id": customer_id,
        "name": name,
        "email": fake.email(),
        "phone_number": fake.phone_number(),
        "birth_date": birth_date,
        "city": fake.city(),
        "state": fake.state(),
    }


def build_product(
    fake: Faker,
    product_id: int,
    base_seed: int = BASE_SEED,
    as_of_date: date | None = None,
) -> dict[str, Any]:
    if product_id <= 0:
        raise ValueError("product_id must be a positive integer")

    fake.seed_instance(derive_seed(base_seed, "product", product_id))
    category = fake.random_element(tuple(PRODUCT_CATALOG.keys()))

    base_price_cents = fake.random_int(
        min=PRODUCT_CATALOG[category]["min_price"] * 100,
        max=PRODUCT_CATALOG[category]["max_price"] * 100,
    )
    base_price = Decimal(base_price_cents) / Decimal(100)

    brand = fake.random_element(PRODUCT_CATALOG[category]["brands"])
    model = fake.bothify("?##").upper()
    description = f"{brand} {category} - {fake.sentence(nb_words=10)}"

    if as_of_date is None:
        price = base_price
    else:
        fake.seed_instance(
            derive_seed(base_seed, "product", product_id, as_of_date.isoformat())
        )
        pct = fake.random_int(min=-30, max=30)
        price = base_price * (Decimal(1) + Decimal(pct) / Decimal(100))

    return {
        "product_id": product_id,
        "name": f"{brand} {category} {model}",
        "price": price.quantize(Decimal("0.01")),
        "description": description,
        "stock": fake.random_int(min=0, max=100),
    }


def _is_peak_date(target_date: date) -> bool:
    return any(
        target_date.month == month and start_day <= target_date.day <= end_day
        for month, start_day, end_day in PEAK_DATE_RANGE
    )


def build_daily_sales(
    sale_date: date,
    customers_by_id: dict[int, dict[str, Any]],
    products_by_id: dict[int, dict[str, Any]],
    base_seed: int = BASE_SEED,
) -> list[dict[str, Any]]:
    rng = random.Random(derive_seed(base_seed, "sales", sale_date.isoformat()))

    if _is_peak_date(sale_date):
        num_sales = rng.randint(PEAK_SALES_RANGE[0], PEAK_SALES_RANGE[1])
    else:
        num_sales = rng.randint(NORMAL_SALES_RANGE[0], NORMAL_SALES_RANGE[1])

    if num_sales > 9_999:
        raise ValueError(f"Daily sales count {num_sales} exceeds max 9999")
    if not customers_by_id or not products_by_id:
        raise ValueError("Customers IDs and Products IDs must not be empty")

    customer_ids = list(customers_by_id.keys())
    product_ids = list(products_by_id.keys())
    date_prefix = int(sale_date.strftime("%Y%m%d")) * 10_000

    rows = []
    for counter in range(1, num_sales + 1):
        sale_id = date_prefix + counter
        customer = customers_by_id[rng.choice(customer_ids)]

        num_products = rng.choices([1, 2, 3, 4], weights=[65, 22, 9, 4], k=1)[0]
        num_products = min(num_products, len(product_ids))
        chosen_products_ids = rng.sample(product_ids, k=num_products)

        for product_id in chosen_products_ids:
            product = products_by_id[product_id]
            quantity = rng.choices([1, 2, 3, 4], weights=[80, 15, 4, 1], k=1)[0]
            rows.append(
                {
                    "sale_id": sale_id,
                    "customer_id": customer["customer_id"],
                    "product_id": product_id,
                    "sale_date": sale_date.isoformat(),
                    "unit_price": product["price"],
                    "quantity": quantity,
                    "shipping_city": customer["city"],
                    "shipping_state": customer["state"],
                }
            )

    return rows


def write_csv_atomic(
    target_path: Path, fieldnames: tuple[str, ...], rows: list[dict[str, Any]]
) -> None:
    if not rows:
        raise ValueError("rows must not be empty")

    target_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = target_path.with_suffix(f"{target_path.suffix}.tmp")

    try:
        with temp_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        temp_path.replace(target_path)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise


def write_batch(
    start_date: date,
    end_date: date | None = None,
    base_seed: int = BASE_SEED,
    output_dir: Path | None = None,
) -> None:
    if start_date < START_DATE:
        raise ValueError("start_date must be after April 20th 2026")
    if end_date is None:
        end_date = start_date
    if end_date < start_date:
        raise ValueError("end_date must be after start_date")

    start_index = (start_date - START_DATE).days
    end_index = (end_date - START_DATE).days

    if output_dir is None:
        project_root = Path(__file__).resolve().parent.parent
        output_dir = project_root / "data" / "raw"

    customers_by_id, daily_customers = {}, []
    products_by_id, daily_products = {}, []

    config = {
        "customers": {
            "entity": "customer",
            "initial": INITIAL_CUSTOMERS,
            "new_range": NEW_CUSTOMERS_RANGE,
            "mod_range": MODIFIED_CUSTOMERS_RANGE,
            "builder": build_customer,
            "by_id": customers_by_id,
            "daily": daily_customers,
        },
        "products": {
            "entity": "product",
            "initial": INITIAL_PRODUCTS,
            "new_range": NEW_PRODUCTS_RANGE,
            "mod_range": MODIFIED_PRODUCTS_RANGE,
            "builder": build_product,
            "by_id": products_by_id,
            "daily": daily_products,
        },
    }

    fake = Faker("es_MX")
    for day in range(end_index + 1):
        current_date = START_DATE + timedelta(days=day)
        for cfg in config.values():
            new_ids, mod_ids = get_daily_ids(
                cfg["entity"],
                day,
                cfg["initial"],
                cfg["new_range"],
                cfg["mod_range"],
                base_seed,
            )

            for new_id in new_ids:
                item = cfg["builder"](fake, new_id, base_seed)
                cfg["by_id"][new_id] = item
                if day >= start_index:
                    cfg["daily"].append(item)

            for mod_cid in mod_ids:
                item = cfg["builder"](fake, mod_cid, base_seed, current_date)
                cfg["by_id"][mod_cid] = item
                if day >= start_index:
                    cfg["daily"].append(item)

        if day >= start_index:
            customers_path = output_dir / "customers" / f"customers_{current_date}.csv"
            products_path = output_dir / "products" / f"products_{current_date}.csv"
            sales_path = output_dir / "sales" / f"sales_{current_date}.csv"

            daily_sales = build_daily_sales(
                current_date, customers_by_id, products_by_id, base_seed
            )

            write_csv_atomic(customers_path, CUSTOMERS_COLUMNS, daily_customers)
            write_csv_atomic(products_path, PRODUCTS_COLUMNS, daily_products)
            write_csv_atomic(sales_path, SALES_COLUMNS, daily_sales)

        daily_customers.clear()
        daily_products.clear()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate synthetic daily CSV files for customers, products and sales (for a single day or date range)."
    )

    parser.add_argument(
        "--date", type=date.fromisoformat, help="single date to generate (YYYY-MM-DD)"
    )
    parser.add_argument(
        "--start-date",
        type=date.fromisoformat,
        help="start date of the range (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--end-date", type=date.fromisoformat, help="end date of the range (YYYY-MM-DD)"
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=BASE_SEED,
        help="base seed for reproducible generation (default: %(default)s)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="base directory for output CSVs (default: data/raw at project root)",
    )

    args = parser.parse_args()
    if not args.date and not args.start_date and not args.end_date:
        parser.error("--date or --start-date/--end-date must be provided")
    if args.date and (args.start_date or args.end_date):
        parser.error("Use --date or --start-date/--end-date, not both of them")
    if bool(args.start_date) != bool(args.end_date):
        parser.error("--start-date and --end-date must be provided together")

    return args


def main() -> None:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s"
    )
    args = parse_args()

    output_label = args.output_dir or "data/raw"

    if args.date:
        logger.info("Generating batch for %s in %s", args.date, output_label)
        write_batch(args.date, base_seed=args.seed, output_dir=args.output_dir)
    else:
        logger.info(
            "Generating batch for %s to %s in %s",
            args.start_date,
            args.end_date,
            output_label,
        )
        write_batch(
            args.start_date,
            args.end_date,
            base_seed=args.seed,
            output_dir=args.output_dir,
        )


if __name__ == "__main__":
    main()
