from typing import Annotated
from fastapi import Depends, Form
from sqlmodel import Field, SQLModel


class ShopUpdate(SQLModel):
    name: str | None = Field(default=None, max_length=1000)
    contact_number: str | None = Field(default=None, max_length=100)
    instagram_link: str | None = Field(default=None, max_length=1000)
    facebook_link: str | None = Field(default=None, max_length=1000)
    tiktok_link: str | None = Field(default=None, max_length=1000)

    @classmethod
    def as_form(cls,
                name: str| None = Form(default=None),
                contact_number: str| None = Form(default=None),
                instagram_link: str | None = Form(default=None),
                facebook_link: str | None = Form(default=None),
                tiktok_link: str | None = Form(default=None)
                ):
        return cls(
            name=name,
            contact_number=contact_number,
            instagram_link=instagram_link,
            facebook_link=facebook_link,
            tiktok_link=tiktok_link
        )


class ShopCreate(SQLModel):
    name: str = Field(max_length=1000)
    contact_number: str = Field(max_length=100)
    instagram_link: str | None = Field(default=None, max_length=1000)
    facebook_link: str | None = Field(default=None, max_length=1000)
    tiktok_link: str | None = Field(default=None, max_length=1000)

    @classmethod
    def as_form(cls,
                name: str = Form(), contact_number: str = Form(),
                instagram_link: str | None = Form(None),
                facebook_link: str | None = Form(None),
                tiktok_link: str | None = Form(None)):
        return cls(
            name=name,
            contact_number=contact_number,
            instagram_link=instagram_link,
            facebook_link=facebook_link,
            tiktok_link=tiktok_link
        )


shop_form = Annotated[ShopCreate, Depends(ShopCreate.as_form)]
shop_update_form = Annotated[ShopUpdate, Depends(ShopUpdate.as_form)]