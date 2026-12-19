from datetime import date
from decimal import Decimal
import hashlib
import random
from typing import Any

from faker import Faker

INITIAL_CUSTOMERS = 5000
INITIAL_PRODUCTS = 500
NEW_CUSTOMERS_RANGE = (50, 70)
NEW_PRODUCTS_RANGE = (5, 10)
MODIFIED_CUSTOMERS_RANGE = (30, 40)
MODIFIED_PRODUCTS_RANGE = (25, 35)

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


def derive_seed(base_seed: int, *parts: object) -> int:
    key = ":".join([str(base_seed), *(str(p) for p in parts)])
    digest = hashlib.sha256(key.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def _daily_new_count(
    base_seed: int, entity: str, day_index: int, new_range: tuple[int, int]
) -> int:
    rng = random.Random(derive_seed(base_seed, entity, "new_count", day_index))
    return rng.randint(new_range[0], new_range[1])


def get_daily_ids(
    base_seed: int,
    entity: str,
    day_index: int,
    initial_count: int,
    new_range: tuple[int, int],
    modified_range: tuple[int, int],
) -> tuple[list[int], list[int]]:
    if day_index < 0:
        raise ValueError("day_index must be >= 0")

    if day_index == 0:
        return list(range(1, initial_count + 1)), []

    existing_count = initial_count
    for prev_day in range(1, day_index):
        existing_count += _daily_new_count(base_seed, entity, prev_day, new_range)

    today_new = _daily_new_count(base_seed, entity, day_index, new_range)
    new_ids = list(range(existing_count + 1, existing_count + today_new + 1))

    rng_mod = random.Random(derive_seed(base_seed, entity, "modified", day_index))
    num_modified = rng_mod.randint(modified_range[0], modified_range[1])
    num_modified = min(num_modified, existing_count)
    modified_ids = sorted(rng_mod.sample(range(1, existing_count + 1), k=num_modified))

    return new_ids, modified_ids


def build_customer(
    base_seed: int, customer_id: int, as_of_date: date | None = None
) -> dict[str, Any]:
    if customer_id <= 0:
        raise ValueError("customer_id must be a positive integer")

    base_fake = Faker("es_MX")
    base_fake.seed_instance(derive_seed(base_seed, "customer", customer_id))
    name = base_fake.name()
    birth_date = base_fake.date_of_birth(minimum_age=18, maximum_age=100).isoformat()

    if as_of_date is None:
        state_fake = base_fake
    else:
        state_fake = Faker("es_MX")
        state_fake.seed_instance(
            derive_seed(base_seed, "customer", customer_id, as_of_date.isoformat())
        )

    return {
        "customer_id": customer_id,
        "name": name,
        "email": state_fake.email(),
        "phone_number": state_fake.phone_number(),
        "birth_date": birth_date,
        "city": state_fake.city(),
        "state": state_fake.state(),
    }


def build_product(
    base_seed: int, product_id: int, as_of_date: date | None = None
) -> dict[str, Any]:
    if product_id <= 0:
        raise ValueError("product_id must be a positive integer")

    base_fake = Faker("es_MX")
    base_fake.seed_instance(derive_seed(base_seed, "product", product_id))
    category = base_fake.random_element(tuple(PRODUCT_CATALOG.keys()))

    base_price_cents = base_fake.random_int(
        min=PRODUCT_CATALOG[category]["min_price"] * 100,
        max=PRODUCT_CATALOG[category]["max_price"] * 100,
    )
    base_price = Decimal(base_price_cents) / Decimal(100)

    brand = base_fake.random_element(PRODUCT_CATALOG[category]["brands"])
    model = base_fake.bothify("?##").upper()
    description = f"{brand} {category} - {base_fake.sentence(nb_words=10)}"

    if as_of_date is None:
        state_fake = base_fake
        price = base_price
    else:
        state_fake = Faker("es_MX")
        state_fake.seed_instance(
            derive_seed(base_seed, "product", product_id, as_of_date.isoformat())
        )
        pct = state_fake.random_int(min=-30, max=30)
        price = base_price * (Decimal(1) + Decimal(pct) / Decimal(100))

    return {
        "product_id": product_id,
        "name": f"{brand} {category} {model}",
        "price": price.quantize(Decimal("0.01")),
        "description": description,
        "stock": state_fake.random_int(min=0, max=100),
    }


if __name__ == "__main__":
    print(build_customer(42, 17))
    print(build_customer(42, 17, date(2026, 12, 18)))
    print()
    print(build_product(42, 17))
    print(build_product(42, 17, date(2026, 12, 18)))
