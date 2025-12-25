from services.orders import (
    OrderCreate,
    OrderItemCreate,
    OrderUpdate,
    OrderDetail,
    create_order,
    get_order_by_id,
    list_orders,
    update_order,
)
from db_models.models import Order, OrderItem, PaymentMethod, User
from sqlmodel import Session
from db_connection import get_test_session
from services.auth import get_user_by_id


def test_crud_order():
    with get_test_session() as session:
        user = get_user_by_id(1, session)
        order = create_order(
            OrderCreate(
                payment_method=PaymentMethod.cash_on_delivery,
                items=[
                    OrderItemCreate(product_id=1, quantity=1),
                    OrderItemCreate(product_id=2, quantity=1),
                ],
            ),
            session,
            user,
        )
        print("Created order: ", order)

        updated_order = update_order(
            order.id, OrderUpdate(status="shipped"), session, get_user_by_id(1, session)
        )
        print("Updated order: ", updated_order)

        fetched_order = get_order_by_id(order.id, session, user)
        print("Fetched order: ", fetched_order)


test_crud_order()
