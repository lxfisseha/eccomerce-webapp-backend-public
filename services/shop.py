import os
import shutil
from pathlib import Path

from fastapi import Form, HTTPException, UploadFile
from sqlmodel import Session, SQLModel

from db_models.models import Shop


class ShopUpdate(SQLModel):
    name: str | None = Form(default=None, max_length=1000)
    contact_number: str | None = Form(default=None, max_length=100)
    instagram_link: str | None = Form(default=None, max_length=1000)
    facebook_link: str | None = Form(default=None, max_length=1000)
    tiktok_link: str | None = Form(default=None, max_length=1000)
    shop_logo: UploadFile | None = Form(default=None)


class ShopCreate(SQLModel):
    name: str = Form(max_length=1000)
    contact_number: str = Form(max_length=100)
    instagram_link: str | None = Form(default=None, max_length=1000)
    facebook_link: str | None = Form(default=None, max_length=1000)
    tiktok_link: str | None = Form(default=None, max_length=1000)
    shop_logo: UploadFile = Form()


def setup_shop(shop_data: ShopCreate, session: Session) -> Shop:
    if not shop_data.shop_logo.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Invalid image file")
    if shop_data.shop_logo.size > 100 * 1024:
        raise HTTPException(status_code=400, detail="Image file too large")

    new_shop = Shop(
        name=shop_data.name,
        contact_number=shop_data.contact_number,
        instagram_link=shop_data.instagram_link,
        facebook_link=shop_data.facebook_link,
        tiktok_link=shop_data.tiktok_link,
    )
    session.add(new_shop)
    session.commit()
    session.refresh(new_shop)

    save_dir = Path("uploads/shop_logos/")
    save_dir.mkdir(parents=True, exist_ok=True)
    file_path = save_dir / str(
        str(new_shop.id) + os.path.splitext(shop_data.shop_logo.filename)[1]
    )

    with file_path.open("wb") as buffer:
        shutil.copyfileobj(shop_data.shop_logo.file, buffer)

    new_shop.shop_logo = str(file_path.resolve())
    session.add(new_shop)
    session.commit()
    session.refresh(new_shop)

    return new_shop


def remove_shop_info(shop_id: int, session: Session) -> None:
    shop = session.get(Shop, shop_id)
    if not shop:
        return
    if shop:
        session.delete(shop)
        session.commit()


def clear_shop_info(session) -> None:
    session.query(Shop).delete()
    session.commit()


def update_shop_info(
    shop_id: int, shop_data: ShopUpdate, session: Session
) -> Shop | None:
    shop = session.get(Shop, shop_id)
    if not shop:
        return

    if shop_data.shop_logo:
        if not shop_data.shop_logo.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Invalid image file")
        if shop_data.shop_logo.size > 100 * 1024:
            raise HTTPException(status_code=400, detail="Image file too large")

        save_dir = Path("uploads/shop_logos/")
        save_dir.mkdir(parents=True, exist_ok=True)

        file_path = save_dir / str(
            str(shop.id) + os.path.splitext(shop_data.shop_logo.filename)[1]
        )

        with file_path.open("wb") as buffer:
            shutil.copyfileobj(shop_data.shop_logo.file, buffer)

        shop.shop_logo = str(file_path.resolve())

    shop_data_dict = shop_data.model_dump(
        exclude_unset=True, exclude_none=True, exclude={"shop_logo"}
    )

    for key, value in shop_data_dict.items():
        setattr(shop, key, value)

    session.add(shop)
    session.commit()
    session.refresh(shop)
    return shop


def get_shop_info(shop_id: int, session: Session) -> Shop | None:
    return session.get(Shop, shop_id)
