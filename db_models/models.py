from sqlmodel import Field, SQLModel
from sqlalchemy_file import ImageField
import sqlalchemy as sa
from enum import Enum
from datetime import datetime

class Shop(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    contact_number: str = Field(max_length=100)
    shop_logo: str = Field()
    
    instagram_link: str | None = Field(default=None, max_length=1000)
    facebook_link: str | None = Field(default=None, max_length=1000)
    tiktok_link: str | None = Field(default=None, max_length=1000)

class Role(Enum):
    admin = "admin"
    customer = "customer"
    seller = "seller"


class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    full_name: str = Field(max_length=255)
    phone_number: str = Field(max_length=100)
    is_active: bool = Field(default=True)
    role: Role | None = Field(sa_column=sa.Column(sa.Enum(Role), default=Role.customer))
    is_verified: bool = Field(default=False)
    created_at: datetime | None = Field(sa_column=sa.Column(sa.DateTime, server_default=sa.func.now()))

class Admin(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(max_length=100, unique=True)
    full_name: str = Field(max_length=255)
    hashed_password: str = Field(max_length=255)



class OTP(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    otp_code: str = Field(max_length=10)
    expires_at: datetime = Field(sa_column=sa.Column(sa.DateTime))

class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=200)
    description: str = Field(max_length=1000)
    price: float

    created_at: str = Field(sa_column=sa.Column(sa.DateTime, server_default=sa.func.now())) 

class ProductImage(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="product.id")
    image_url: str = Field(sa_column=ImageField())

class Category(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    description: str = Field(max_length=500)

class ProductCategoryLink(SQLModel, table=True):
    product_id: int = Field(foreign_key="product.id", primary_key=True)
    category_id: int = Field(foreign_key="category.id", primary_key=True)


class Order(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    total_amount: float
    status: str = Field(max_length=50)
    created_at: str = Field(sa_column=sa.Column(sa.DateTime, server_default=sa.func.now())) 
    
class OrderItem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="order.id")
    product_id: int = Field(foreign_key="product.id")
    quantity: int
    price_per_item: float

class Cart(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    created_at: str = Field(sa_column=sa.Column(sa.DateTime, server_default=sa.func.now()))

class CartItem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    cart_id: int = Field(foreign_key="cart.id")
    product_id: int = Field(foreign_key="product.id")
    quantity: int

class Review(SQLModel, table=True):
    id: int| None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    msg: str
    created_at: str = Field(sa_column=sa.Column(sa.DateTime, server_default=sa.func.now())) 
    rating: int = Field(sa_column=sa.Column(sa.Integer))
    product_id: int = Field(foreign_key="product.id")

class Inventory(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="product.id")
    quantity: int
    warehouse_location: str = Field(max_length=200)
    last_updated: str = Field(sa_column=sa.Column(sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now()))