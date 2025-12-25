from datetime import datetime

from fastapi import HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import selectinload
from sqlmodel import Field, Session, SQLModel, select

from db_models.models import Admin, Category, Product, ProductImage
from services.auth_admin import current_admin_dep


class ProductCreate(SQLModel):
    name: str
    description: str
    price: float
    discount_percentage: float | None = Field(gt=0, lt=100, default=None)


class ProductUpdate(SQLModel):
    name: str | None = None
    description: str | None = None
    price: float | None = None
    discount_percentage: float | None = Field(gt=0, lt=100, default=None)


class ProductDetail(SQLModel):
    id: int
    name: str
    description: str
    price: float
    discount_percentage: float | None
    admin_id: int
    created_at: datetime | None
    categories: list[Category]
    images: list[ProductImage]

    class Config:
        from_attributes = True


class FilterParams(SQLModel):
    page: int = Query(default=1)
    limit: int = Query(default=21)
    search: str = Query(default=None)
    order_by: str = Query(default="created_at")
    order_dir: str = Query(default="desc")
    max_price: float | None = Query(default=None, gt=0)
    min_price: float | None = Query(default=None, gt=0)
    category_id: int | None = Query(default=None)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.limit


def create_product(
    product_data: ProductCreate, current_admin: Admin, session: Session
) -> Product:
    product = Product.model_validate(
        product_data, update={"admin_id": current_admin.id}
    )

    session.add(product)
    session.commit()
    session.refresh(product)

    return product


def update_product(
    product_id, product_data: ProductUpdate, session: Session
) -> Product:
    product = get_product_by_id(product_id, session)

    product_data_dict = product_data.model_dump(exclude_unset=True)

    for key, value in product_data_dict.items():
        setattr(product, key, value)

    session.add(product)
    session.commit()
    session.refresh(product)

    return product


def delete_product(product_id, session: Session):
    product = get_product_by_id(product_id, session)

    session.delete(product)
    session.commit()

    return True


def get_product_by_id(product_id: int, session: Session) -> Product:
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(404, detail="Product not found.")

    return product


def get_products(filter_params: FilterParams, session: Session) -> list[Product]:
    statement = select(Product)
    if filter_params.search:
        search_pattern = f"%{filter_params.search}%"
        statement = statement.where(
            or_(
                Product.name.ilike(search_pattern),
                Product.description.ilike(search_pattern),
            )
        )
    if filter_params.category_id is not None:
        statement = statement.join(Product.categories).where(
            Category.id == filter_params.category_id
        )
    if filter_params.min_price is not None:
        statement = statement.where(Product.price >= filter_params.min_price)
    if filter_params.max_price is not None:
        statement = statement.where(Product.price <= filter_params.max_price)
    if filter_params.order_by in ["price", "created_at", "name"]:
        order_column = getattr(Product, filter_params.order_by)
        if filter_params.order_dir == "desc":
            order_column = order_column.desc()
        else:
            order_column = order_column.asc()
        statement = statement.order_by(order_column)

    statement = (
        statement.offset(filter_params.offset)
        .limit(filter_params.limit)
        .options(selectinload(Product.images), selectinload(Product.categories))
    )
    products = session.exec(statement).all()
    return products


def get_product_details(product_id: int, session: Session):
    stmnt = (
        select(Product)
        .where(Product.id == product_id)
        .options(selectinload(Product.images), selectinload(Product.categories))
    )
    product = session.exec(stmnt).first()
    if not product:
        raise HTTPException(404, "Product not found")

    return ProductDetail.model_validate(product)
