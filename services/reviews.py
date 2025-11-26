from db_models.models import Review
from sqlmodel import SQLModel, Session, Field, select
from fastapi import HTTPException
from services.products import get_product_by_id
from db_models.models import User

class ReviewCreate(SQLModel):
    product_id: int = Field(foreign_key="product.id")
    rating: int = Field(lt=6, gt=0)
    msg: str

class ReviewUpdate(SQLModel):
    rating: int | None = Field(default=None, lt=6, gt=0)
    msg: str | None = Field(default=None)

def create_review(review_data: ReviewCreate, user: User, session: Session) -> Review:
    if not get_product_by_id(review_data.product_id, session):
        raise HTTPException(404, "Product not found")
    
    review = Review.model_validate(review_data, update={"user_id": user.id})
    session.add(review)
    session.commit()
    session.refresh(review)
    return review

def get_review(review_id: int, session: Session) -> Review | None:
    review = session.get(Review, review_id)
    if not review:
        raise HTTPException(404, detail="Review not found")
    return review

def get_reviews_for_product(product_id: int, session: Session) -> list[Review]:
    statement = select(Review).where(Review.product_id == product_id)
    reviews = session.exec(statement).all()
    return reviews

def update_review(review_id: int, review_data: ReviewUpdate, user: User, session: Session) -> Review | None:
    review = get_review(review_id, session)
    if not review.user_id == user.id:
        raise HTTPException(403, detail="Not enough permissions to update this review")
    for key, value in review_data.model_dump(exclude_unset=True).items():
        setattr(review, key, value)
    session.add(review)
    session.commit()
    session.refresh(review)
    return review

def delete_review(review_id: int, user: User, session: Session) -> bool:
    review = get_review(review_id, session)
    session.delete(review)
    if not review.user_id == user.id:
        raise HTTPException(403, detail="Not enough permissions to delete this review")
    session.commit()
    return True