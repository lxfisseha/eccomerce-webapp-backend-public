from db_models.models import Admin, Review, ReviewImage
from sqlmodel import SQLModel, Session, Field, select
from fastapi import HTTPException, Form, UploadFile
from services.products import get_product_by_id
from db_models.models import User
from services.auth import UserPublic
from sqlalchemy.orm import selectinload
from services.auth_admin import AdminPublic

import shutil
from datetime import datetime
from pathlib import Path
import os


class ReviewCreate(SQLModel):
    product_id: int = Field(foreign_key="product.id")
    rating: int = Field(lt=6, gt=0)
    replied_to: int | None = Field(default=None)
    msg: str | None = Field(default=None)


class ReviewImageResponse(SQLModel):
    id: int
    review_id: int
    image_url: str


class ReviewUpdate(SQLModel):
    rating: int | None = Field(default=None, lt=6, gt=0)
    msg: str | None = Field(default=None)


class ReviewImageCreate(SQLModel):
    review_id: int = Form()
    images: list[UploadFile] = Form()


class Reply(SQLModel):
    user_id: int | None
    admin_id: int | None
    msg: str | None = None
    replied_to: int
    user: UserPublic | None = None
    admin: AdminPublic | None = None

    class Config:
        from_attributes = True


class ReviewDetail(SQLModel):
    id: int
    user_id: int | None
    admin_id: int | None
    product_id: int
    msg: str | None = None
    rating: int
    created_at: datetime
    replied_to: int | None = None

    replies: list[Reply] = []
    images: list[ReviewImage] = []
    user: UserPublic | None = None
    admin: AdminPublic | None = None

    class Config:
        from_attributes = True


def create_review(
    review_data: ReviewCreate, session: Session, user: User = None, admin: Admin = None
) -> Review:
    if not get_product_by_id(review_data.product_id, session):
        raise HTTPException(404, "Product not found")

    if review_data.replied_to:
        replied_to = session.get(Review, review_data.replied_to)
        if not replied_to:
            raise HTTPException(404, "Review not found")
        if not (replied_to.product_id == review_data.product_id):
            raise HTTPException(422, "invalid data input")
    if user:
        review = Review.model_validate(review_data, update={"user_id": user.id})
    elif admin:
        review = Review.model_validate(review_data, update={"admin_id": admin.id})
    else:
        raise HTTPException(401, "Not Authenticated")

    session.add(review)
    session.commit()
    session.refresh(review)
    return review


def get_review(review_id: int, session: Session) -> Review | None:
    statement = (
        select(Review)
        .where(Review.id == review_id)
        .options(selectinload(Review.images))
    )
    review = session.exec(statement).first()
    if not review:
        raise HTTPException(404, detail="Review not found")
    print(review)
    return ReviewDetail.model_validate(review)


def get_reviews_for_product(product_id: int, session: Session) -> list[Review]:
    statement = select(Review).where(Review.product_id == product_id)
    reviews = session.exec(statement).all()
    return reviews


def update_review(
    review_id: int, review_data: ReviewUpdate, user: User, session: Session
) -> Review | None:
    review = session.get(Review, review_id)
    if not review:
        raise HTTPException(404, detail="Review not found")
    if not review.user_id == user.id:
        raise HTTPException(403, detail="Not enough permissions to update this review")
    for key, value in review_data.model_dump(exclude_unset=True).items():
        setattr(review, key, value)
    session.add(review)
    session.commit()
    session.refresh(review)
    return get_review(review.id, session)


def delete_review(
    review_id: int, user: User, session: Session, admin: Admin = None
) -> bool:
    review = session.get(Review, review_id)
    if not review:
        raise HTTPException(404, "Review not found")
    session.delete(review)
    if not review.user_id == user.id and not admin:
        raise HTTPException(403, detail="Not enough permissions to delete this review")
    session.commit()
    return True


def save_image(image: UploadFile, dest_dir: str, file_name: str) -> str:
    save_dir = Path(dest_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    file_path = save_dir / file_name

    with file_path.open("wb") as buffer:
        shutil.copyfileobj(image.file, buffer)

    return str(file_path.resolve())


def delete_file(file_path: str):
    if os.path.isfile(file_path):
        os.remove(file_path)
        return True
    return False


def add_image_to_review(
    image_data: ReviewImageCreate, current_user: User, session: Session
) -> list[ReviewImage]:
    review = get_review(image_data.review_id, session)
    if not review.user_id == current_user.id:
        raise HTTPException(
            403, detail="Not enough permissions to add image to this review"
        )

    review_images = []
    for image_file in image_data.images:
        if not image_file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Invalid image file")
        if image_file.size > 1024 * 1024:
            raise HTTPException(status_code=400, detail="Image size exceeds 1 MB limit")

        review_image = ReviewImage(review_id=review.id, image_url=None)

        session.add(review_image)
        session.flush()

        new_file_name = str(review_image.id) + os.path.splitext(image_file.filename)[1]

        file_path = save_image(image_file, "uploads/review_images", new_file_name)
        review_image.image_url = file_path

        review_images.append(review_image)

    session.commit()
    return review_images


def delete_review_image(
    review_image_id: int, current_user: User, session: Session
) -> bool:
    review_image = session.get(ReviewImage, review_image_id)
    if not review_image:
        raise HTTPException(404, detail="Review image not found")

    if not review_image.review.user_id == current_user.id:
        raise HTTPException(
            403, detail="Not enough permissions to delete this review image"
        )

    if not delete_file(review_image.image_url):
        raise HTTPException(500, detail="Failed to delete image file")

    session.delete(review_image)
    session.commit()
    return True
