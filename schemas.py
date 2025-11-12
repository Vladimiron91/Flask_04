from pydantic import BaseModel, Field


class CategoryCreateSchema(BaseModel):
    name: str = Field(..., max_length=100)
    description: str = Field(..., max_length=225)


class CategoryResponseSchema(CategoryCreateSchema):
    id: int


class ProductCreateSchema(BaseModel):
    name: str = Field(..., max_length=100)
    price: float
    in_stock: bool
    category_name: str


class ProductResponseSchema(BaseModel):
    id: int
    name: str
    price: float
    in_stock: bool
    category_id: int


class ProductInfoSchema(BaseModel):
    name: str
    price: float


class CategoryWithProductsSchema(BaseModel):
    id: int
    name: str
    description: str
    products: list[ProductInfoSchema]
