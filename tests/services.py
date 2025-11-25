from db_connection import get_test_session
from services.shop import ShopUpdate
from services.shop import ShopCreate
from services.shop import get_shop, remove_shop_info, setup_shop, update_shop_info


def test_shop_services():
    with get_test_session() as session:
        shop_data = ShopCreate(
            name="Test Shop",
            contact_number="1234567890",
            shop_logo="path/to/logo.png",
            instagram_link="https://instagram.com/testshop",
            facebook_link="https://facebook.com/testshop",
            tiktok_link="https://tiktok.com/@testshop"
        )
        new_shop = setup_shop(shop_data, session)
        print("Created Shop:", new_shop)

        fetched_shop = get_shop(new_shop.id, session)
        print("Fetched Shop:", fetched_shop)

        update_data = ShopUpdate(
            name="Updated Test Shop"
        )
        updated_shop = update_shop_info(new_shop.id, update_data, session)
        print("Updated Shop:", updated_shop)

        remove_shop_info(new_shop.id, session)
        print("Shop removed.")