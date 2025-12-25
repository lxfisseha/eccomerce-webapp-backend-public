from typing import Annotated

from fastapi import APIRouter, Body

from db_connection import SessionDep
from services.auth import current_user_dep
from services.auth_admin import current_admin_dep
from services.orders import (OrderCreate, OrderUpdate, PaymentMethod,
                             create_order, get_order_by_id, list_all_orders,
                             list_orders, update_order)

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get("/")
def get_user_orders(session: SessionDep, current_user: current_user_dep):
    return list_orders(session, current_user)


@router.get("/all")
def get_all_orders(session: SessionDep, current_admin: current_admin_dep):
    return list_all_orders(session)


@router.post("/")
def create_order_route(
    order_data: OrderCreate, session: SessionDep, current_user: current_user_dep
):
    return create_order(order_data, session, current_user)


@router.put("/{order_id}")
def change_order_status_admin(
    order_id: int,
    order_data: OrderUpdate,
    session: SessionDep,
    current_admin: current_admin_dep,
):
    return update_order(
        order_id, order_data, session, None, current_admin=current_admin
    )


@router.put("/{order_id}/delivered")
def change_order_status_delivered_route(
    order_id: int, session: SessionDep, current_user: current_user_dep
):
    order_data = OrderUpdate(status="delivered")
    return update_order(order_id, order_data, session, current_user)


@router.put("/{order_id}/cancel")
def change_order_status_cancelled_route(
    order_id: int, session: SessionDep, current_user: current_user_dep
):
    order_data = OrderUpdate(status="cancelled")
    return update_order(order_id, order_data, session, current_user)


@router.put("/{order_id}/payment-method")
def change_order_payment_method_route(
    order_id: int,
    payment_method: Annotated[PaymentMethod, Body(embed=True)],
    session: SessionDep,
    current_user: current_user_dep,
):
    order_data = OrderUpdate(payment_method=payment_method)
    return update_order(order_id, order_data, session, current_user)


@router.get("/{order_id}")
def get_order_detail(
    order_id: int, session: SessionDep, current_user: current_user_dep
):
    return get_order_by_id(order_id, session, current_user)
