import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from products import get_product_by_name, add_product, update_product_price, delete_product

app = FastAPI()

class ProductCreate(BaseModel):
    name: str = Field( min_length=2)
    price: float = Field( gt=0)
    stock: int = Field( ge=0)

class ProductPriceUpdate(BaseModel):
    name: str = Field(min_length=2)
    price: float = Field(gt=0)

@app.get("/products/by-name")
def read_product(name: str):
    with psycopg.connect(dbname="pos_system") as conn:
        with conn.cursor() as cur:
            product = get_product_by_name(cur, name)

            if product is None:
                raise HTTPException(
                    status_code=404,
                    detail="Product not found."
                )

            return {"product": product}


@app.post("/products", status_code=201)
def create_product(product: ProductCreate):
    with psycopg.connect(dbname="pos_system") as conn:
        with conn.cursor() as cur:
            add_product(cur, product.name, product.price, product.stock)
            return {"message": "Product added successfully."}

@app.patch("/products/price")
def change_product_price(product: ProductPriceUpdate):
    with psycopg.connect(dbname="pos_system") as conn:
        with conn.cursor() as cur:
            update_product_price(cur, product.name, product.price)
            if cur.rowcount == 0:
                raise HTTPException(status_code=404, detail="Product not found.")
            return {"message": "Product price updated successfully."}


@app.delete("/products/{product_id}")
def remove_product(product_id: int):
    with psycopg.connect(dbname="pos_system") as conn:
        with conn.cursor() as cur:
            delete_product(cur, product_id)
            if cur.rowcount == 0:
                raise HTTPException(status_code=404, detail="Product not found.")
            return {"message": "Product deleted successfully."}