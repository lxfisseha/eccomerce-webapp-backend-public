from services.cart import *
from db_connection import get_test_session
from services.auth import get_user_by_id

def test_cart():
    with get_test_session() as session:
        current_user = get_user_by_id(1, session)
        new_cart = create_cart(session, current_user)
        print("New Cart Created:", new_cart)

        item_data1 = CartItemCreate(product_id=1, quantity=2)
        added_item1 = add_item_to_cart(session, current_user, item_data1) 
        print("Item Added to Cart:", added_item1)
        
        item_data2 = CartItemCreate(product_id=1, quantity=3)
        added_item2 = add_item_to_cart(session, current_user, item_data2) 
        print("Same item Added to Cart:", added_item2)
    
        item_data3 = CartItemCreate(product_id=3, quantity=2)
        added_item3 = add_item_to_cart(session, current_user, item_data3) 
        print("Different item Added to Cart:", added_item3)

        update_item = update_cart_item_quantity(session, added_item3.id, 5, current_user)
        print("Cart Item Quantity Updated:", update_item)

        cart_items = get_cart_items(session, current_user)
        print("Cart Items Retrieved:", cart_items)

        if remove_item_from_cart(session, current_user, added_item1.id):
            print("Item Removed from Cart:", added_item1.id)
        
        if delete_cart(session, current_user):
            print("Cart Deleted Successfully")

        
        
test_cart()