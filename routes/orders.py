from fastapi import APIRouter, Body
from services.orders import create_order, update_order, list_orders, get_order_by_id, OrderCreate, OrderUpdate, PaymentMethod
from db_connection import SessionDep
from services.auth import current_user_dep
from typing import Annotated

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.get("/")
def get_user_orders(session: SessionDep, current_user: current_user_dep):
    orders = list_orders(session, current_user)
    return orders

@router.post("/")
def create_order_route(order_data: OrderCreate,session:SessionDep, current_user: current_user_dep):
    order = create_order(order_data,session, current_user)
    return order

@router.put("/{order_id}/delivered")
def change_order_status_delivered_route(order_id:int, session:SessionDep, current_user: current_user_dep):
    order_data = OrderUpdate(status="delivered")
    updated_order = update_order(order_id, order_data, session, current_user)
    return updated_order

@router.put("/{order_id}/cancel")
def change_order_status_cancelled_route(order_id:int, session:SessionDep, current_user: current_user_dep):
    order_data = OrderUpdate(status="cancelled")
    updated_order = update_order(order_id, order_data, session, current_user)
    return updated_order

@router.put("/{order_id}/payment-method")
def change_order_payment_method_route(order_id:int, payment_method : Annotated[PaymentMethod, Body(embed=True)], session:SessionDep, current_user: current_user_dep):
    order_data = OrderUpdate(payment_method=payment_method)
    updated_order = update_order(order_id, order_data, session, current_user)
    return updated_order

@router.get("/{order_id}")
def get_order_detail(order_id:int, session:SessionDep, current_user: current_user_dep):
    order = get_order_by_id(order_id, session, current_user)
    return order
