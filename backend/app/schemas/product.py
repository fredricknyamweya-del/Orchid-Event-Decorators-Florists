from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ProductInput(BaseModel):
    id: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    name: str = Field(min_length=2, max_length=120)
    category: Literal["bouquet", "package"]
    price: int = Field(ge=0, le=10_000_000)
    image: str = Field(min_length=1, max_length=500)
    description: str = Field(min_length=2, max_length=500)
    includes: list[str] | None = Field(default=None, max_length=12)


class ProductRead(ProductInput):
    model_config = ConfigDict(from_attributes=True)