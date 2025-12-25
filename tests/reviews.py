from services.reviews import (
    create_review,
    get_reviews_for_product,
    update_review,
    delete_review,
    ReviewCreate,
    ReviewUpdate,
)
from services.products import get_product_by_id
from db_connection import get_test_session
from services.reviews import ReviewImageCreate, add_image_to_review, delete_review_image
from fastapi import UploadFile
from services.auth import get_user_by_id


def test_review_service():
    with get_test_session() as session:
        product = get_product_by_id(1, session)
        user = get_user_by_id(1, session)

        review_data = ReviewCreate(product_id=product.id, rating=4, msg="Good product.")
        review = create_review(review_data, session)
        print("Created Review:", review)

        update_data = ReviewUpdate(rating=5, msg="Excellent product!")
        updated_review = update_review(review.id, update_data, user, session)
        print("Updated Review:", updated_review)

        print("Fetched review: ", get_reviews_for_product(product.id, session))

        if delete_review(review.id, user, session):
            print("Review deleted successfully")
        else:
            print("Failed to delete review")


def test_review_image_service():
    with get_test_session() as session:
        user = get_user_by_id(1, session)
        review = create_review(
            ReviewCreate(product_id=1, rating=5, msg="Great!"), user, session
        )
        file = open("tests/test.png", "rb")
        image_data = ReviewImageCreate(
            review_id=review.id,
            images=[
                UploadFile(
                    filename="test.png",
                    size=file.__sizeof__(),
                    file=file,
                    headers={"content-type": "image/png"},
                )
            ],
        )
        review_images = add_image_to_review(image_data, session)
        print("Added Review Image:", review_images)

        if delete_review_image(review_images[0].id, session):
            print("Review image file deleted successfully")
        else:
            print("Failed to delete review image file")


# test_review_service()
# test_review_image_service()
