from fastapi import APIRouter, HTTPException

from db_connection import SessionDep
from services.product_categories import CategoryUpdate, Category, CategoryCreate,\
                                        get_product_categories,create_category, update_category, delete_category ,\
                                        link_product_to_categories, unlink_product_from_category
from services.auth_admin import current_admin_dep


router = APIRouter(prefix="/categories",tags=["product_categories"])

@router.get("/", response_model=list[Category])
def read_product_categories(session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")
    categories = get_product_categories(session)
    return categories

@router.post("/", response_model=Category)
def create_product_category_route(category_data: CategoryCreate, session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")
    
    category = create_category(category_data, session)
    return category

@router.put("/{category_id}", response_model=Category)
def update_product_category_route(category_id: int, category_data: CategoryUpdate, session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")
    
    category = update_category(category_id, category_data, session, current_admin)
    return category

@router.delete("/{category_id}")
def delete_product_category_route(category_id: int, session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")
    
    if delete_category(category_id, session, current_admin):
        return {"detail": "Category deleted successfully"}
    else: 
        return {"detail": "Failed to delete category"}

@router.post("/link-product/{product_id}/{category_id}")
def link_product_to_category_route(product_id:int, category_id: int, session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")
    
    link = link_product_to_categories(product_id, [category_id], session)
    return {"detail": "Product linked to category successfully", "link": link}

@router.delete("/unlink-product/{product_id}/{category_id}")
def unlink_product_from_category_route(product_id:int, category_id: int, session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")
    
    if unlink_product_from_category(product_id, category_id, session):
        return {"detail": "Product unlinked from category successfully"}
    else:
        return {"detail": "Failed to unlink product from category"}