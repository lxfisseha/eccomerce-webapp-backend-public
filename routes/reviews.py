from typing import Annotated

from fastapi import APIRouter, Form, HTTPException

from db_connection import SessionDep
from services.auth import current_user_dep
from services.auth_admin import current_admin_dep, current_admin_or_user_dep
from services.reviews import (Review, ReviewCreate, ReviewImageCreate,
                              ReviewImageResponse, ReviewUpdate,
                              add_image_to_review, create_review,
                              delete_review, delete_review_image, get_review,
                              get_reviews_for_product, update_review)

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.get("/product/{product_id}")
def get_product_reviews(
    product_id: int,
    current_admin_or_user: current_admin_or_user_dep,
    session: SessionDep,
):
    reviews = get_reviews_for_product(product_id, session)
    return reviews


@router.get("/{review_id}")
def get_review_detail(
    review_id: int,
    current_admin_or_user: current_admin_or_user_dep,
    session: SessionDep,
):
    review = get_review(review_id, session)
    return review


@router.post("/")
def create_review_route(
    review_data: ReviewCreate, current_user: current_user_dep, session: SessionDep
):
    review = create_review(review_data, session, user=current_user)
    return review


@router.post("/admin")
def create_review_route_by_admin(
    review_data: ReviewCreate, current_admin: current_admin_dep, session: SessionDep
):
    review = create_review(review_data, session, admin=current_admin)
    return review


@router.put("/{review_id}")
def update_review_route(
    review_id: int,
    review_data: ReviewUpdate,
    current_user: current_user_dep,
    session: SessionDep,
):
    review = update_review(review_id, review_data, current_user, session)
    return review


@router.delete("/{review_id}")
def delete_review_route(
    review_id: int, current_user: current_user_dep, session: SessionDep
):
    if delete_review(review_id, current_user, session):
        return {"detail": "Review deleted successfully"}
    else:
        return {"detail": "Failed to delete review"}


@router.post("/images/", response_model=list[ReviewImageResponse])
def add_image_to_review_route(
    image_data: Annotated[ReviewImageCreate, Form()],
    current_user: current_user_dep,
    session: SessionDep,
):
    review_images = add_image_to_review(image_data, current_user, session)
    return review_images


@router.delete("/images/{review_image_id}")
def delete_review_image_route(
    review_image_id: int, current_user: current_user_dep, session: SessionDep
):
    if delete_review_image(review_image_id, current_user, session):
        return {"detail": "Review image deleted successfully"}
    else:
        return {"detail": "Failed to delete review image"}
