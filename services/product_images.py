from fastapi import HTTPException, UploadFile, Form


import shutil
from pathlib import Path
import os

from db_models.models import Product, ProductImage, ImageTags
from services.auth_admin import current_admin_dep
from services.products import get_product_by_id

from sqlmodel import Session, SQLModel


class ProductImageCreate(SQLModel):
    product_id: int = Form()
    images: list[UploadFile] = Form()
    tags: ImageTags | None = Form(default=None)

def save_image(image:UploadFile, dest_dir:str, file_name: str) -> str:
    save_dir = Path(dest_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    file_path = save_dir / file_name

    with file_path.open("wb") as buffer:
        shutil.copyfileobj(image.file, buffer)

    return str(file_path.resolve())


def create_product_images(image_data: ProductImageCreate, session: Session, current_admin: current_admin_dep) -> ProductImage:
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")

    product_images = []
    product: Product = get_product_by_id(image_data.product_id, session)
    for image in image_data.images:
        if not image.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Invalid image file")
        if image.size > 1024 * 1024:
            raise HTTPException(status_code=400, detail="Image size exceeds 1 MB limit")

        product_image = ProductImage(product_id=product.id, image_url=None, tags=image_data.tags)

        session.add(product_image)
        session.commit()
        session.refresh(product_image)

        new_file_name = str(product_image.id) + os.path.splitext(image.filename)[1]

        file_path = save_image(image, "uploads/product_images", new_file_name)
        product_image.image_url = file_path

        session.add(product_image)
        session.commit()
        session.refresh(product_image)

        product_images.append(product_image)

    return product_images


def delete_file(file_path: str):
    if os.path.isfile(file_path):
        os.remove(file_path)
        return True
    return False


def remove_product_images(product_image_id: int, session: Session) -> bool:

    product_image = session.get(ProductImage, product_image_id)
    if not product_image:
        raise HTTPException(404, detail="Product image not found")

    if not delete_file(product_image.image_url):
        raise HTTPException(500, detail="Failed to delete image file")

    session.delete(product_image)
    session.commit()

    return True