from fastapi import FastAPI
from routes import shop as shop_routes, auth as auth_routes, admin as admin_routes

app = FastAPI()
app.include_router(shop_routes.router)
app.include_router(auth_routes.router)
app.include_router(admin_routes.router)