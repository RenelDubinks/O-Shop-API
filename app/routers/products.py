from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import PRODUCTS_FILE
from app.core.storage import read_json_file, write_json_file
from app.routers.auth import get_current_user
from app.schemas.products import ProductCreate, ProductResponse, ProductUpdate

router = APIRouter(prefix="/products", tags=["Products"])


def _get_next_product_id(products: list[dict]) -> int:
    if not products:
        return 1
    return max(int(p.get("id", 0)) for p in products) + 1


@router.get("", response_model=list[ProductResponse])
def list_products() -> list[dict]:
    return read_json_file(PRODUCTS_FILE, default=[])


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int) -> dict:
    products = read_json_file(PRODUCTS_FILE, default=[])
    product = next((p for p in products if int(p.get("id", -1)) == product_id), None)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produit introuvable.")
    return product


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    product_in: ProductCreate,
    _current_user: dict = Depends(get_current_user),
) -> dict:
    products = read_json_file(PRODUCTS_FILE, default=[])
    new_product = {
        "id": _get_next_product_id(products),
        "name": product_in.name,
        "description": product_in.description,
        "price": product_in.price,
        "stock": product_in.stock,
        "category": product_in.category,
        "is_available": product_in.is_available,
        "created_at": date.today().isoformat(),
    }
    products.append(new_product)
    write_json_file(PRODUCTS_FILE, products)
    return new_product


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_in: ProductUpdate,
    _current_user: dict = Depends(get_current_user),
) -> dict:
    products = read_json_file(PRODUCTS_FILE, default=[])
    for index, item in enumerate(products):
        if int(item.get("id", -1)) == product_id:
            updates = product_in.model_dump(exclude_none=True)
            updated_item = {**item, **updates}
            products[index] = updated_item
            write_json_file(PRODUCTS_FILE, products)
            return updated_item

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produit introuvable.")


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    _current_user: dict = Depends(get_current_user),
) -> None:
    products = read_json_file(PRODUCTS_FILE, default=[])
    remaining = [p for p in products if int(p.get("id", -1)) != product_id]
    if len(remaining) == len(products):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produit introuvable.")
    write_json_file(PRODUCTS_FILE, remaining)