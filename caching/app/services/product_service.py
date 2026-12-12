import logging
from decimal import Decimal

from app.repositories.product_repository import (
    get_product_by_id,
    update_product_price
)
from app.cache import get_cache, set_cache, delete_cache
from app.schemas import ProductResponse


logger = logging.getLogger("uvicorn.error")


def get_product_cache_key(product_id: int) -> str:
    return f"product:{product_id}"


def get_product(product_id: int):
    cache_key = get_product_cache_key(product_id)

    cached_product = get_cache(cache_key)

    if cached_product is not None:
        logger.info("Cache HIT: %s", cache_key)
        return cached_product

    logger.info("Cache MISS: %s", cache_key)

    product = get_product_by_id(product_id)

    if product is None:
        return None

    product_data = ProductResponse.model_validate(
        product
    ).model_dump(mode="json")

    set_cache(cache_key, product_data)

    return product_data


def update_product(product_id: int, price: Decimal):
    product = update_product_price(product_id, price)

    if product is None:
        return None

    cache_key = get_product_cache_key(product_id)

    delete_cache(cache_key)

    logger.info("Cache INVALIDATED: %s", cache_key)

    return product