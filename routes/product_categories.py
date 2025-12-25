from typing import Annotated

from fastapi import APIRouter, Body, HTTPException

from db_connection import SessionDep
from services.auth_admin import current_admin_dep, current_admin_or_user_dep
from services.product_categories import (Category, CategoryCreate,
                                         CategoryUpdate, LinkProductCategory,
                                         create_category, delete_category,
                                         get_product_categories,
                                         link_product_to_category,
                                         unlink_product_from_category,
                                         update_category)

router = APIRouter(prefix="/categories", tags=["product_categories"])


@router.get("/", response_model=list[Category])
def read_product_categories(
    session: SessionDep, current_admin_or_user: current_admin_or_user_dep
):
    categories = get_product_categories(session)
    return categories


@router.post("/", response_model=Category)
def create_product_category_route(
    category_data: CategoryCreate, session: SessionDep, current_admin: current_admin_dep
):
    category = create_category(category_data, session)
    return category


@router.put("/{category_id}", response_model=Category)
def update_product_category_route(
    category_id: int,
    category_data: CategoryUpdate,
    session: SessionDep,
    current_admin: current_admin_dep,
):
    category = update_category(category_id, category_data, session)
    return category


@router.delete("/{category_id}")
def delete_product_category_route(
    category_id: int, session: SessionDep, current_admin: current_admin_dep
):
    if delete_category(category_id, session):
        return {"detail": "Category deleted successfully"}
    else:
        return {"detail": "Failed to delete category"}


@router.post("/link-product")
def link_product_to_category_route(
    link_data: LinkProductCategory,
    session: SessionDep,
    current_admin: current_admin_dep,
):
    link = link_product_to_category(link_data, session)
    return {"detail": "Product linked to category successfully", "link": link}


@router.post("/unlink-product")
def unlink_product_from_category_route(
    link_data: LinkProductCategory,
    session: SessionDep,
    current_admin: current_admin_dep,
):
    if unlink_product_from_category(link_data, session):
        return {"detail": "Product unlinked from category successfully"}
    else:
        return {"detail": "Failed to unlink product from category"}
