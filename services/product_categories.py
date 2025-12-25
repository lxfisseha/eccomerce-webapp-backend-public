from fastapi import HTTPException
from sqlmodel import SQLModel, Session, select

from db_models.models import Category, Product, ProductCategoryLink
from services.auth_admin import current_admin_dep, Session


class CategoryCreate(SQLModel):
    name: str
    description: str


class CategoryUpdate(SQLModel):
    name: str | None = None
    description: str | None = None


class LinkProductCategory(SQLModel):
    product_id: int
    category_id: int


def get_product_categories(session: Session) -> list[Category]:
    stmnt = select(Category)
    categories = session.exec(stmnt).all()
    return categories


def create_category(category_data: CategoryCreate, session: Session) -> Category:
    category = Category.model_validate(category_data)
    session.add(category)
    session.commit()
    session.refresh(category)
    return category


def update_category(
    category_id: int, category_data: CategoryUpdate, session: Session
) -> Category:
    category: Category = session.get(Category, category_id)
    if not category:
        raise HTTPException(404, detail="Category not found")

    category_data_dict = category_data.model_dump(exclude_unset=True)
    for key, value in category_data_dict.items():
        setattr(category, key, value)

    session.add(category)
    session.commit()
    session.refresh(category)

    return category


def delete_category(category_id: int, session: Session):
    category: Category = session.get(Category, category_id)
    if not category:
        raise HTTPException(404, detail="Category not found")

    session.delete(category)
    session.commit()
    return True


def get_category_by_id(category_id: int, session: Session) -> Category:
    category: Category = session.get(Category, category_id)
    if not category:
        raise HTTPException(404, detail="Category not found")
    return category


def link_product_to_category(
    link_data: LinkProductCategory, session: Session
) -> list[ProductCategoryLink]:
    product: Product = session.get(Product, link_data.product_id)
    if not product:
        raise HTTPException(404, detail="Product not found")

    category = session.get(Category, link_data.category_id)
    if not category:
        raise HTTPException(404, detail="Category not found")

    link_stmnt = select(ProductCategoryLink).where(
        ProductCategoryLink.category_id == link_data.category_id
        and ProductCategoryLink.product_id == link_data.product_id
    )

    existing_link = session.exec(link_stmnt).first()
    if existing_link:
        raise HTTPException(400, detail="Product is already linked to this category")

    link = ProductCategoryLink(product_id=product.id, category_id=category.id)
    session.add(link)
    session.commit()
    session.refresh(link)

    return link


def unlink_product_from_category(
    link_data: LinkProductCategory, session: Session
) -> bool:
    link_stmnt = select(ProductCategoryLink).where(
        ProductCategoryLink.category_id == link_data.category_id
        and ProductCategoryLink.product_id == link_data.product_id
    )

    links = session.exec(link_stmnt).all()
    if not links:
        raise HTTPException(404, detail="Category not found for product")

    for link in links:
        session.delete(link)

    session.commit()
    return True
