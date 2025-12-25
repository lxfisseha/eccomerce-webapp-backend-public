from typing import Annotated

from fastapi import APIRouter, Form, HTTPException

from db_connection import SessionDep
from services.auth_admin import current_admin_dep
from services.product_images import (ProductImage, ProductImageCreate,
                                     ProductImageResponse,
                                     create_product_images,
                                     remove_product_images)

router = APIRouter(prefix="/product-images", tags=["product_images"])


@router.post("/", response_model=list[ProductImageResponse])
def upload_product_images_route(
    image_data: Annotated[ProductImageCreate, Form()],
    session: SessionDep,
    current_admin: current_admin_dep,
):
    images = create_product_images(image_data, session)
    return images


@router.delete("/{image_id}")
def delete_product_image_route(
    image_id: int, session: SessionDep, current_admin: current_admin_dep
):
    if remove_product_images(image_id, session):
        return {"detail": "Product image deleted"}
    else:
        return {"detail": "Failed to delete product image"}
