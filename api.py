import psycopg

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from products import (
    add_product,
    delete_product,
    get_all_products,
    get_product_by_id,
    get_product_by_name,
    update_product_price,
    decrease_stock,
    increase_stock,
    add_stock_movement,
    get_stock_movements,get_stock_summary
)


app = FastAPI(
    title="POS Backend API",
    description="REST API for product and inventory management.",
    version="0.1.0",
)


# Database connection
def get_db():
    with psycopg.connect(dbname="pos_system") as conn:
        yield conn


# Exception handlers
@app.exception_handler(psycopg.OperationalError)
async def database_error_handler(
    request: Request,
    exc: psycopg.OperationalError,
):
    return JSONResponse(
        status_code=503,
        content={"detail": "Database unavailable."},
    )


# Pydantic models
class ProductCreate(BaseModel):
    name: str = Field(min_length=2)
    price: float = Field(gt=0)
    stock: int = Field(ge=0)


class ProductPriceUpdate(BaseModel):
    name: str = Field(min_length=2)
    price: float = Field(gt=0)

class StockDecrease(BaseModel):
    quantity: int = Field(gt=0)

class StockIncrease(BaseModel):
    quantity: int = Field(gt=0, le=100000)


# Product endpoints
@app.get("/products", tags=["Products"])
def list_products(conn=Depends(get_db)):
    with conn.cursor() as cur:
        products = get_all_products(cur)
        return {"products": products}


@app.get("/products/by-name", tags=["Products"])
def read_product(name: str, conn=Depends(get_db)):
    with conn.cursor() as cur:
        product = get_product_by_name(cur, name)

        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found.",
            )

        return {"product": product}


@app.get("/products/{product_id}", tags=["Products"])
def read_product_by_id(product_id: int, conn=Depends(get_db)):
    with conn.cursor() as cur:
        product = get_product_by_id(cur, product_id)
        

        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found.",
            )

        return {"product": product}


@app.get("/products/{product_id}/movements", tags=["Products"])
def stock_movements(product_id:int,  limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0,), conn=Depends(get_db)):
    with conn.cursor() as cur:
        product = get_product_by_id(cur, product_id)
        
        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found.",
            )
        movements = get_stock_movements(cur, product_id,limit, offset)
        return {"movements": movements}


@app.get("/products/{product_id}/stock-summary", tags=["Products"])
def stock_summary(product_id:int, conn=Depends(get_db)):
    with conn.cursor() as cur:
        product = get_product_by_id(cur, product_id)


        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found.",
            )
        stock_summary = get_stock_summary(cur, product_id)
        return stock_summary
        
        



@app.post("/products", status_code=201, tags=["Products"])
def create_product(product: ProductCreate, conn=Depends(get_db)):
    try:
        with conn.cursor() as cur:
            add_product(
                cur,
                product.name,
                product.price,
                product.stock,
            )
            conn.commit()

        return {"message": "Product added successfully."}

    except psycopg.errors.UniqueViolation as exc:
        raise HTTPException(
            status_code=409,
            detail="Product with this name already exists.",
        ) from exc


@app.patch("/products/price", tags=["Products"])
def change_product_price(
    product: ProductPriceUpdate,
    conn=Depends(get_db),
):
    with conn.cursor() as cur:
        affected_rows = update_product_price(
            cur,
            product.name,
            product.price,
        )

        if affected_rows == 0:
            raise HTTPException(
                status_code=404,
                detail="Product not found.",
            )

        conn.commit()

        return {"message": "Product price updated successfully."}

@app.patch("/products/{product_id}/decrease-stock", tags=["Products"])
def decrease_product_stock(
    product_id: int,
    data: StockDecrease,
    conn=Depends(get_db)
):
    with conn.cursor() as cur:
        affected_rows = decrease_stock(
            cur,
            product_id,
            data.quantity
        )
        if affected_rows == 0:
            product = get_product_by_id(cur, product_id)
            if product is None:
                raise HTTPException(
                            status_code=404,
                            detail="Product not found.",
                        )
            raise HTTPException(
                status_code= 409,
                detail="Insufficient stock.",
            )
        add_stock_movement(
            cur,
            product_id,
            "OUT",
            data.quantity
        )
        conn.commit()

        return  {"message": "Product stock decreased successfully."}

@app.patch("/products/{product_id}/increase-stock", tags=["Products"])
def increase_product_stock(
    product_id: int,
    data: StockIncrease,
    conn=Depends(get_db)
):
    with conn.cursor() as cur:
        affected_rows = increase_stock(
            cur,
            product_id,
            data.quantity
            )
        
        if affected_rows == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Product not found.",
                                )
        add_stock_movement(
            cur,
            product_id,
            "IN",
            data.quantity
        )
        
        
        conn.commit()

        return  {"message": "Product stock increased successfully."}
        
       


@app.delete("/products/{product_id}", tags=["Products"])
def remove_product(product_id: int, conn=Depends(get_db)):
    with conn.cursor() as cur:
        affected_rows = delete_product(cur, product_id)

        if affected_rows == 0:
            raise HTTPException(
                status_code=404,
                detail="Product not found.",
            )

        conn.commit()

        return {"message": "Product deleted successfully."}

