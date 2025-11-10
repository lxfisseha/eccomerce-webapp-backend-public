from fastapi import FastAPI
from routes import shop as shop_routes

app = FastAPI()
app.include_router(shop_routes.router)