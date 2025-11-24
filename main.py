from fastapi import FastAPI
from routes import shop, auth, admin, products , product_categories, product_images


app = FastAPI()

app.include_router(product_images.router)
app.include_router(product_categories.router)
app.include_router(products.router)

app.include_router(shop.router)
app.include_router(auth.router)
app.include_router(admin.router)
