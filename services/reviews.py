from db_models.models import Admin, Review, ReviewImage
from sqlmodel import SQLModel, Session, Field, select
from fastapi import HTTPException, Form, UploadFile
from services.products import get_product_by_id
from db_models.models import User
from sqlalchemy.orm import selectinload

import shutil
from datetime import datetime
from pathlib import Path
import os

class ReviewCreate(SQLModel):
    product_id: int = Field(foreign_key="product.id")
    rating: int = Field(lt=6, gt=0)
    msg: str | None = Field(default=None)

class ReviewUpdate(SQLModel):
    rating: int | None = Field(default=None, lt=6, gt=0)
    msg: str | None = Field(default=None)

class ReviewImageCreate(SQLModel):
    review_id: int = Form()
    images: list[UploadFile] = Form()

class ReviewDetail(SQLModel):
    id: int
    user_id: int
    product_id: int
    msg: str | None = None
    rating: int
    created_at: datetime
    images: list[ReviewImage] = []

def create_review(review_data: ReviewCreate, user: User, session: Session) -> Review:
    if not get_product_by_id(review_data.product_id, session):
        raise HTTPException(404, "Product not found")
    
    review = Review.model_validate(review_data, update={"user_id": user.id})
    session.add(review)
    session.commit()
    session.refresh(review)
    return review

def get_review(review_id: int, session: Session) -> Review | None:
    statement = select(Review).where(Review.id == review_id).options(selectinload(Review.images))
    review = session.exec(statement).first()
    if not review:
        raise HTTPException(404, detail="Review not found")
    print(review)
    return ReviewDetail.model_validate(review)

def get_reviews_for_product(product_id: int, session: Session) -> list[Review]:
    statement = select(Review).where(Review.product_id == product_id)
    reviews = session.exec(statement).all()
    return reviews

def update_review(review_id: int, review_data: ReviewUpdate, user: User, session: Session) -> Review | None:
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

def delete_review(review_id: int, user: User, session: Session, admin: Admin = None) -> bool:
    review = get_review(review_id, session)
    session.delete(review)
    if not review.user_id == user.id and not admin:
        raise HTTPException(403, detail="Not enough permissions to delete this review")
    session.commit()
    return True

def save_image(image:UploadFile, dest_dir:str, file_name: str) -> str:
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

def add_image_to_review(image_data: ReviewImageCreate, current_user: User, session: Session) -> ReviewImage:
    review = get_review(image_data.review_id, session)
    if not review.user_id == current_user.id:
        raise HTTPException(403, detail="Not enough permissions to add image to this review")
    
    review_images = []
    for image_file in image_data.images:
        if not image_file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Invalid image file")
        if image_file.size > 1024 * 1024:
            raise HTTPException(status_code=400, detail="Image size exceeds 1 MB limit")
        
        review_image = ReviewImage(review_id=review.id, image_url=None)

        session.add(review_image)
        session.commit()
        session.refresh(review_image)

        new_file_name = str(review_image.id) + os.path.splitext(image_file.filename)[1]

        file_path = save_image(image_file, "uploads/review_images", new_file_name)
        review_image.image_url = file_path
        session.add(review_image)
        session.commit()
        session.refresh(review_image)
        review_images.append(review_image)

    return review_images

def delete_review_image(review_image_id: int, current_user: User, session: Session) -> bool:
    review_image = session.get(ReviewImage, review_image_id)
    if not review_image:
        raise HTTPException(404, detail="Review image not found")

    if not review_image.review.user_id == current_user.id:
        raise HTTPException(403, detail="Not enough permissions to delete this review image")
   
    if not delete_file(review_image.image_url):
        raise HTTPException(500, detail="Failed to delete image file")

    session.delete(review_image)
    session.commit()
    return True
