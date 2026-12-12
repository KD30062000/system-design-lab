from fastapi import APIRouter, HTTPException

from app.schemas import ProductResponse, ProductUpdate
from app.services.product_service import (
    get_product,
    update_product
)


router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


@router.get("/{product_id}", response_model=ProductResponse)
def fetch_product(product_id: int):
    product = get_product(product_id)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product


@router.patch("/{product_id}", response_model=ProductResponse)
def modify_product(product_id: int, payload: ProductUpdate):
    product = update_product(product_id, payload.price)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product