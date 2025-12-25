from db_models.models import Order, OrderItem, PaymentMethod, User
from services.products import ProductDetail
from services.auth import UserPublic
from services.products import get_product_by_id
from services.auth_admin import Admin

from sqlmodel import Session, select, SQLModel
from sqlalchemy.orm import selectinload
from fastapi import HTTPException
from datetime import datetime


class OrderItemCreate(SQLModel):
    product_id: int
    quantity: int


class OrderItemPublic(SQLModel):
    quantity: int
    price_per_item: float

    product: ProductDetail

    class Config:
        from_attributes = True


class OrderCreate(SQLModel):
    payment_method: PaymentMethod
    items: list[OrderItemCreate]


class OrderUpdate(SQLModel):
    status: str | None = None
    payment_method: PaymentMethod | None = None


class OrderDetail(SQLModel):
    id: int
    user_id: int
    total_amount: float
    status: str
    payment_method: PaymentMethod
    created_at: datetime
    user: UserPublic
    items: list[OrderItemPublic]

    class Config:
        from_attributes = True


def create_order(
    order_data: OrderCreate, session: Session, current_user: User
) -> Order:

    new_order: Order = Order(
        payment_method=order_data.payment_method,
        user_id=current_user.id,
        status="pending",
        total_amount=0.00,
    )
    session.add(new_order)
    session.commit()
    session.refresh(new_order)

    total_amount = 0
    if not order_data.items:
        raise HTTPException(
            status_code=400, detail="Order must contain at least one item"
        )

    for item_data in order_data.items:
        product = get_product_by_id(item_data.product_id, session)
        order_item: OrderItem = OrderItem(
            order_id=new_order.id,
            product_id=item_data.product_id,
            quantity=item_data.quantity,
            price_per_item=product.price,
        )
        session.add(order_item)
        total_amount += product.price * item_data.quantity

    new_order.total_amount = total_amount
    session.commit()
    session.refresh(new_order)
    return new_order


def get_order_by_id(order_id: int, session: Session, current_user: User) -> Order:
    statement = (
        select(Order).where(Order.id == order_id).options(selectinload(Order.items))
    )
    order = session.exec(statement).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if not order.user_id == current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this order")

    return OrderDetail.model_validate(order)


def list_orders(
    session: Session, current_user: User, skip: int = 0, limit: int = 10
) -> list[OrderDetail]:
    res = []
    statement = (
        select(Order)
        .offset(skip)
        .limit(limit)
        .where(Order.status == "pending")
        .where(Order.user_id == current_user.id)
        .options(selectinload(Order.items))
    )
    orders = session.exec(statement).all()
    for order in orders:
        res.append(OrderDetail.model_validate(order))
    return res


def list_all_orders(session: Session, skip: int = 0, limit: int = 10):
    res = []
    statement = (
        select(Order)
        .offset(skip)
        .limit(limit)
        .where(Order.status == "pending")
        .options(selectinload(Order.items), selectinload(Order.user))
    )
    orders = session.exec(statement).all()
    for order in orders:
        res.append(OrderDetail.model_validate(order))
    return res


def update_order(
    order_id: int,
    order_data: OrderUpdate,
    session: Session,
    current_user: User,
    current_admin: Admin = None,
) -> Order:
    order = session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if not current_admin:
        if not order.user_id == current_user.id:
            raise HTTPException(
                status_code=403, detail="Not authorized to update this order"
            )

    for key, value in order_data.model_dump(exclude_unset=True).items():
        setattr(order, key, value)

    session.add(order)
    session.commit()
    session.refresh(order)
    return order
