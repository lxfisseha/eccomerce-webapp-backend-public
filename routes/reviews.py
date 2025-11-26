from fastapi import APIRouter, HTTPException
from services.reviews import ReviewCreate, ReviewUpdate, Review, \
    get_review, get_reviews_for_product, create_review, update_review, delete_review
from db_connection import SessionDep
from services.auth import current_user_dep


router  = APIRouter(prefix="/reviews", tags=["Reviews"])

@router.get("/product/{product_id}")
def get_product_reviews(product_id: int, current_user: current_user_dep, session: SessionDep, ):
    reviews = get_reviews_for_product(product_id, session)
    return reviews

@router.get("/{review_id}")
def get_review_detail(review_id: int, current_user: current_user_dep, session: SessionDep):
    review = get_review(review_id, session)
    return review

@router.post("/")
def create_review_route(review_data: ReviewCreate, current_user: current_user_dep, session: SessionDep):
    review = create_review(review_data, current_user, session)
    return review

@router.put("/{review_id}")
def update_review_route(review_id: int, review_data: ReviewUpdate, current_user: current_user_dep, session: SessionDep):
    review = update_review(review_id, review_data, current_user, session)
    return review

@router.delete("/{review_id}")
def delete_review_route(review_id: int, current_user: current_user_dep, session: SessionDep):
    if delete_review(review_id, current_user ,session):
        return {"detail": "Review deleted successfully"}
    else:
        return {"detail": "Failed to delete review"}