from datetime import datetime
from enum import Enum

import sqlalchemy as sa
from sqlalchemy_file import ImageField
from sqlmodel import Field, Relationship, SQLModel


class Shop(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    contact_number: str = Field(max_length=100)
    shop_logo: str | None = Field(default=None)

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
    created_at: datetime | None = Field(
        sa_column=sa.Column(sa.DateTime, server_default=sa.func.now())
    )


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


class ProductCategoryLink(SQLModel, table=True):
    product_id: int = Field(foreign_key="product.id", primary_key=True)
    category_id: int = Field(foreign_key="category.id", primary_key=True)


class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=200)
    description: str = Field(max_length=1000)
    price: float = Field(gt=0)
    discount_percentage: float | None = Field(gt=0, lt=100, default=None)

    admin_id: int = Field(foreign_key="admin.id")
    created_at: str | None = Field(
        sa_column=sa.Column(sa.DateTime, server_default=sa.func.now()), default=None
    )

    images: list["ProductImage"] = Relationship(back_populates="product")
    categories: list["Category"] = Relationship(
        link_model=ProductCategoryLink, back_populates="products"
    )


class ImageTags(Enum):
    thumbnail = "thumbnail"
    gallery = "gallery"
    detail = "detail"
    main = "main"


class ProductImage(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    product_id: int = Field(
        foreign_key="product.id", ondelete="SET NULL", nullable=True
    )
    image_url: str | None = Field(sa_column=ImageField(), default=None)
    tags: ImageTags = Field(
        sa_column=sa.Column(sa.Enum(ImageTags)), default=ImageTags.gallery
    )

    product: "Product" = Relationship(back_populates="images")


class Category(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    description: str = Field(max_length=500)

    products: list["Product"] = Relationship(
        link_model=ProductCategoryLink, back_populates="categories"
    )


class Review(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int | None = Field(foreign_key="user.id", default=None)
    admin_id: int | None = Field(foreign_key="admin.id", default=None)
    product_id: int = Field(foreign_key="product.id")
    replied_to: int | None = Field(foreign_key="review.id", default=None)
    msg: str | None = Field(default=None)
    rating: int | None = Field(sa_column=sa.Column(sa.Integer), default=None)

    user: User | None = Relationship()
    admin: Admin | None = Relationship()

    images: list["ReviewImage"] = Relationship(back_populates="review")
    created_at: str = Field(
        sa_column=sa.Column(sa.DateTime, server_default=sa.func.now()), default=None
    )
    replies: list["Review"] = Relationship()


class ReviewImage(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    review_id: int = Field(foreign_key="review.id")
    image_url: str | None = Field(sa_column=ImageField(), default=None)

    review: "Review" = Relationship(back_populates="images")


class PaymentMethod(Enum):
    bank_transfer = "bank_transfer"
    cash_on_delivery = "cash_on_delivery"


class Order(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    total_amount: float
    status: str = Field(max_length=50)
    payment_method: PaymentMethod = Field(
        sa_column=sa.Column(sa.Enum(PaymentMethod)),
        default=PaymentMethod.cash_on_delivery,
    )
    created_at: datetime | None = Field(
        sa_column=sa.Column(sa.DateTime, server_default=sa.func.now()), default=None
    )

    items: list["OrderItem"] = Relationship(back_populates="order")
    user: User = Relationship()


class OrderItem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="order.id")
    product_id: int = Field(foreign_key="product.id")
    quantity: int
    price_per_item: float

    order: Order = Relationship(back_populates="items")
    product: "Product" = Relationship()


class Cart(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    created_at: str = Field(
        sa_column=sa.Column(sa.DateTime, server_default=sa.func.now())
    )

    items: list["CartItem"] = Relationship(back_populates="cart")
    user: "User" = Relationship()


class CartItem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    cart_id: int = Field(foreign_key="cart.id")  # add on delete cascade
    product_id: int = Field(foreign_key="product.id")
    quantity: int

    cart: "Cart" = Relationship(back_populates="items")
    product: "Product" = Relationship()


# class Inventory(SQLModel, table=True):
#     id: int | None = Field(default=None, primary_key=True)
#     product_id: int = Field(foreign_key="product.id")
#     quantity: int
#     warehouse_location: str = Field(max_length=200)
#     last_updated: str = Field(
#         sa_column=sa.Column(
#             sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now()
#         )
#     )
