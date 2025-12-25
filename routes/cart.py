from fastapi import APIRouter, Body

from db_connection import SessionDep
from services.auth import current_user_dep
from services.auth_admin import current_admin_dep
from services.cart import (CartItemCreate, add_item_to_cart, create_cart,
                           delete_cart, get_cart_details, list_carts,
                           remove_item_from_cart, update_cart_item_quantity)

router = APIRouter(prefix="/cart", tags=["Cart"])


@router.post("/")
def create_cart_route(current_user: current_user_dep, session: SessionDep):
    cart = create_cart(session, current_user)
    return cart


@router.post("/items/")
def add_item_to_cart_route(
    item_data: CartItemCreate, current_user: current_user_dep, session: SessionDep
):
    cart_item = add_item_to_cart(session, current_user, item_data)
    return cart_item


@router.get("/details/")
def get_cart_details_route(current_user: current_user_dep, session: SessionDep):
    items = get_cart_details(session, current_user)
    return items


@router.delete("/")
def delete_cart_route(current_user: current_user_dep, session: SessionDep):
    if delete_cart(session, current_user):
        return {"detail": "Cart deleted successfully"}
    else:
        return {"detail": "Failed to delete cart"}


@router.delete("/items/{item_id}")
def remove_item_from_cart_route(
    item_id: int, current_user: current_user_dep, session: SessionDep
):
    if remove_item_from_cart(session, current_user, item_id):
        return {"detail": "Item removed from cart successfully"}
    else:
        return {"detail": "Failed to remove item from cart"}


@router.put("/items/{item_id}")
def update_cart_item_quantity_route(
    item_id: int,
    current_user: current_user_dep,
    session: SessionDep,
    quantity: int = Body(..., embed=True),
):
    updated_item = update_cart_item_quantity(session, item_id, quantity, current_user)
    return updated_item


@router.get("/all")
def list_customer_carts(current_admin: current_admin_dep, session: SessionDep):
    return list_carts(session)
