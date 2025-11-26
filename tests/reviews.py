from services.reviews import create_review, get_reviews_for_product, update_review, delete_review, ReviewCreate, ReviewUpdate
from services.products import get_product_by_id
from db_connection import get_test_session




def test_review_service():
    with get_test_session() as session:
        product = get_product_by_id(1, session)
        review_data = ReviewCreate(product_id=product.id, rating=4, msg="Good product.")
        review = create_review(review_data, session)
        print("Created Review:", review)

        update_data = ReviewUpdate(rating=5, msg="Excellent product!")
        updated_review = update_review(review.id, update_data, user, session)
        print("Updated Review:", updated_review)

        print("Fetched review: ", get_reviews_for_product(product.id, session))

        if delete_review(review.id, session):
            print("Review deleted successfully")
        else:
            print("Failed to delete review")
        

test_review_service()