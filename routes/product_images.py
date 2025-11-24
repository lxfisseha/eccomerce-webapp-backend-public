from fastapi import APIRouter, HTTPException, Form

from db_connection import SessionDep
from services.product_images import ProductImage, ProductImageCreate, \
                                         create_product_images, remove_product_images
from services.auth_admin import current_admin_dep

from typing import Annotated


router = APIRouter(
    prefix="/product-images",
    tags=["product_images"]
    )

@router.post("/", response_model=list[ProductImage])
def upload_product_images_route(image_data: Annotated[ProductImageCreate, Form()], session: SessionDep, current_admin: current_admin_dep):
    images = create_product_images(image_data, session, current_admin)
    return images

@router.delete("/{image_id}")
def delete_product_image_route(image_id: int, session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")

    if remove_product_images(image_id, session):    
        return {"detail": "Product image deleted"}
    else: 
        return {"detail": "Failed to delete product image"}
