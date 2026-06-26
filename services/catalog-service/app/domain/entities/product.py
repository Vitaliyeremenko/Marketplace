from pydantic import BaseModel, Field


class Product(BaseModel):
    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    price: float = Field(ge=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    in_stock: int = Field(default=0, ge=0)
