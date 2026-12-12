from pydantic import BaseModel, Field
from decimal import Decimal


class ProductResponse(BaseModel):
    id: int
    name: str
    price: Decimal


class ProductUpdate(BaseModel):
    price: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2
    )