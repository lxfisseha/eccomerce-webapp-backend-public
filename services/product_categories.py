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


def get_product_categories(session: Session) -> list[Category]:
    stmnt = select(Category)
    categories = session.exec(stmnt).all()
    return categories

def create_category(category_data: CategoryCreate, session:Session)-> Category:
    category = Category.model_validate(category_data)
    session.add(category)
    session.commit()
    session.refresh(category)
    return category


def update_category(category_id: int, category_data: CategoryUpdate, session: Session, current_admin: current_admin_dep) -> Category:
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")
    category: Category = session.get(Category, category_id)
    if not category:
        raise HTTPException(404, detail="Category not found")

    category_data_dict = category_data.model_dump(exclude_unset=True)
    for key,value in category_data_dict.items():
        setattr(category, key, value)

    session.add(category)
    session.commit()
    session.refresh(category)

    return category


def delete_category(category_id: int,  session: Session, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")
    category: Category = session.get(Category, category_id)
    if not category:
        raise HTTPException(404, detail="Category not found")

    session.delete(category)
    session.commit()
    return True


def get_category_by_id(category_id: int, session:Session) -> Category:
    category: Category = session.get(Category, category_id)
    if not category:
        raise HTTPException(404, detail="Category not found")
    return category


def link_product_to_categories(product_id:int, category_ids: list[int], session:Session) -> list[ProductCategoryLink]:
    links = []
    product: Product = session.get(Product, product_id)
    if not product:
        raise HTTPException(404, detail="Product not found")

    for category_id in category_ids:
        category = session.get(Category, category_id)
        if not category:
            raise HTTPException(404, detail="Category not found")

        link = ProductCategoryLink(product_id=product.id, category_id=category.id)
        session.add(link)
        session.commit()
        session.refresh(link)
        links.append(link)

    return links


def unlink_product_from_category(product_id:int, category_id: int, session:Session,):
    link_stmnt = select(ProductCategoryLink).\
        where(ProductCategoryLink.category_id == category_id and ProductCategoryLink.product_id == product_id)

    links = session.exec(link_stmnt).all()
    if not links:
        raise HTTPException(404, detail="Category not found for product")

    for link in links:
        session.delete(link)

    session.commit()
    return True