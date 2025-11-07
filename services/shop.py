from sqlmodel import SQLModel, Field
from db_models.models import Shop
from sqlalchemy_file import ImageField


class ShopCreate(SQLModel):
    name: str = Field(max_length=1000)
    contact_number: str = Field(max_length=100)
    shop_logo: str = Field(sa_column=ImageField())

    instagram_link: str | None = Field(default=None, max_length=1000)
    facebook_link: str | None = Field(default=None, max_length=1000)
    tiktok_link: str | None = Field(default=None, max_length=1000)

class ShopUpdate(SQLModel):
    name: str | None = Field(default=None, max_length=1000)
    contact_number: str | None = Field(default=None, max_length=100)
    shop_logo: str | None = Field(default=None, sa_column=ImageField())

    instagram_link: str | None = Field(default=None, max_length=1000)
    facebook_link: str | None = Field(default=None, max_length=1000)
    tiktok_link: str | None = Field(default=None, max_length=1000)


def setup_shop(shop_data: ShopCreate, session) -> Shop:
    new_shop = Shop.model_validate(shop_data)
    session.add(new_shop)
    session.commit()
    session.refresh(new_shop)
    return new_shop

def remove_shop_info(shop_id: int, session) -> None:
    shop = session.get(Shop, shop_id)
    if not shop:
        return
    if shop:
        session.delete(shop)
        session.commit()

def clear_shop_info(session)-> None:
    session.query(Shop).delete()
    session.commit()
    
def update_shop_info(shop_id: int, shop_data: ShopUpdate, session) -> Shop | None:
    shop = session.get(Shop, shop_id)
    if not shop:
        return None
    shop_data_dict = shop_data.model_dump(exclude_unset=True)
    for key, value in shop_data_dict.items():
        setattr(shop, key, value)
    session.add(shop)
    session.commit()
    session.refresh(shop)
    return shop

def get_shop(shop_id: int, session) -> Shop | None:
    return session.get(Shop, shop_id)   
