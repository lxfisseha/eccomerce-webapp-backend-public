from db_models.models import Cart, CartItem, User

from sqlmodel import Session, select, SQLModel, Field, delete
from fastapi import HTTPException, status

class CartItemCreate(SQLModel):
    product_id: int
    quantity: int = Field(default=1, ge=1)

def update_cart_item_quantity(session: Session, item_id: int, quantity: int, current_user: User) -> CartItem:
    
    item = session.get(CartItem, item_id)
    
    if not item:    
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found."
        )
    
    if item.cart.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to modify this cart item."
        )

    item.quantity = quantity
    session.add(item)
    session.commit()
    session.refresh(item)
    return item

def create_cart(session: Session, current_user: User) -> Cart:
    existing_cart = session.exec(select(Cart).where(Cart.user_id == current_user.id)).first()
    if existing_cart:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cart already exists for this user."
        )
    new_cart = Cart(user_id=current_user.id)
    session.add(new_cart)
    session.commit()
    session.refresh(new_cart)
    return new_cart

def add_item_to_cart(session: Session,current_user: User, item_data: CartItemCreate) -> CartItem:
    cart = session.exec(select(Cart).where(Cart.user_id == current_user.id)).first()
    if not cart:
        cart = create_cart(session, current_user)
    
    if cart.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to modify this cart."
        )
    
    existing_item = session.exec(
        select(CartItem).where(
            (CartItem.cart_id == cart.id) &
            (CartItem.product_id == item_data.product_id)
        )
    ).first()
    if existing_item:
        existing_item.quantity += item_data.quantity
        session.add(existing_item)
        session.commit()
        session.refresh(existing_item)
        return existing_item

    new_item = CartItem.model_validate(item_data, update={"cart_id": cart.id})
    session.add(new_item)
    session.commit()
    session.refresh(new_item)
    return new_item

def get_cart_items(session: Session, current_user: User) -> list[CartItem]:
    cart = session.exec(select(Cart).where(Cart.user_id == current_user.id)).first()
    if not cart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart not found."
        )
    items = session.exec(select(CartItem).where(CartItem.cart_id == cart.id)).all()
    return items

def delete_cart(session: Session, current_user: User) -> bool:
    cart = session.exec(select(Cart).where(Cart.user_id == current_user.id)).first()
    if not cart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart not found."
        )
    
    items_sttmnt = delete(CartItem).where(CartItem.cart_id == cart.id)
    session.exec(items_sttmnt)

    session.delete(cart)
    session.commit()
    return True

def remove_item_from_cart(session: Session, current_user: User, item_id: int) -> bool:
    item = session.get(CartItem, item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found."
        )
    cart = session.get(Cart, item.cart_id)
    if not cart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart not found."
        )
    
    if cart.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to modify this cart."
        )
    session.delete(item)
    session.commit()
    return True