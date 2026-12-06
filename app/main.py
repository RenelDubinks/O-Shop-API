from fastapi import FastAPI

from app.routers import auth, products

app = FastAPI(title="O'Shop API", version="1.0.0")

app.include_router(auth.router)
app.include_router(products.router)


@app.get("/")
def root() -> dict:
    return {"message": "O'Shop API opérationnelle"}