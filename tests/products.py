from fastapi import UploadFile, HTTPException

from services.product_categories import (
    CategoryCreate,
    CategoryUpdate,
    create_category,
    delete_category,
    get_category_by_id,
    link_product_to_category,
    unlink_product_from_category,
    update_category,
)
from services.product_images import create_product_images, remove_product_images
from services.products import *
from services.auth_admin import get_admin_by_id, AdminCreate
from db_connection import get_test_session
import os


def test_create_product():
    with get_test_session() as session:
        product_data = ProductCreate(
            name="White allstar",
            description="very good product",
            price=13.5,
            discount_percentage=20,
        )
        admin = get_admin_by_id(4, session)
        product = create_product(product_data, session, admin)
        print("Created product: ", product)


def test_update_product():
    with get_test_session() as session:
        product_data = ProductUpdate(discount_percentage=30)
        admin = get_admin_by_id(4, session)
        product = get_product_by_id(1, session)
        print("Product before update: ", product)
        product = update_product(1, product_data, session)
        print("Updated_product: ", product)


def test_delete_product():
    with get_test_session() as session:
        product = get_product_by_id(1, session)
        print("Product before delete: ", product)
        admin = get_admin_by_id(4, session)

        if delete_product(1, session, admin):
            print("Product deleted")


def test_upload_image():
    with get_test_session() as session:
        admin = get_admin_by_id(1, session)
        product = get_product_by_id(1, session)
        file = open("uploads\\logoipsum-391.png", "rb")
        image_file = UploadFile(
            file,
            size=file.__sizeof__(),
            filename="namefile.png",
            headers={"content-type": "image/png"},
        )

        image = create_product_images(product.id, [image_file], session, admin)
        print("Created image file: ", image)


def test_delete_uploaded_image():
    with get_test_session() as session:
        admin = get_admin_by_id(1, session)
        product = get_product_by_id(1, session)
        file = open("uploads\\logoipsum-391.png", "rb")

        image_file = UploadFile(
            file,
            size=file.__sizeof__(),
            filename="namefile.png",
            headers={"content-type": "image/png"},
        )
        image = create_product_images(product.id, [image_file], session, admin)[0]
        print("Created image file: ", image)

        if remove_product_images(image.id, session, admin):
            print("Deleted image: ")


def test_create_catagory():
    with get_test_session() as session:
        admin = get_admin_by_id(1, session)
        category_data = CategoryCreate(name="Shoes", description="All kinds of shoes")
        category = create_category(category_data, session, admin)
        print("Created category: ", category)


def test_delete_catagory():
    with get_test_session() as session:
        admin = get_admin_by_id(1, session)
        category = get_category_by_id(1, session)
        print("Category before delete: ", category)

        if delete_category(1, session, admin):
            print("Category deleted")


def test_update_category():
    with get_test_session() as session:
        category_data = CategoryUpdate(description="Various kinds of shoes")
        category = get_category_by_id(1, session)
        print("Category before update: ", category)
        category = update_category(1, category_data, session)
        print("Updated_category: ", category)


def test_link_product_category():
    with get_test_session() as session:
        admin = get_admin_by_id(1, session)
        product = get_product_by_id(1, session)
        category = get_category_by_id(1, session)

        linked_category = link_product_to_category(
            product.id,
            [
                category.id,
            ],
            session,
            admin,
        )
        print("Linked category: ", linked_category)


def test_remove_linked_product_category():
    with get_test_session() as session:
        admin = get_admin_by_id(1, session)
        product = get_product_by_id(1, session)
        category = get_category_by_id(1, session)

        if unlink_product_from_category(product.id, category.id, session, admin):
            print("Unlinked category")


def test_get_products():
    with get_test_session() as session:
        admin = get_admin_by_id(1, session)
        filter_params = FilterParams(
            min_price=10,
            max_price=20,
            skip=0,
        )
        products = get_products(filter_params, session)
        print("Filtered products: ", products)


def test_get_product_details():
    with get_test_session() as session:
        admin = get_admin_by_id(1, session)
        product_details = get_product_details(1, session, admin)
        print("Product details: ", product_details)


# test_get_products()

# test_create_catagory()
# test_link_product_category()
# test_upload_image()

# test_get_product_details()


# test_remove_linked_product_category()
# test_create_product()


# test_update_category()
# test_delete_catagory()

# test_delete_uploaded_image()
# test_delete_product()
# test_update_product()
