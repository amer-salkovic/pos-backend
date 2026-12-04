# POS backend

A small POS backend built with FastAPI and PostgreSQL. It currently supports creating products, finding a product by name, updating its price, and deleting it.

## API

| Method | Route | Behavior |
| --- | --- | --- |
| GET | `/products/by-name?name=...` | Find a product by its full name, ignoring case; return its price and stock. |
| POST | `/products` | Add a product with `name`, `price`, and `stock`; return HTTP 201. |
| PATCH | `/products/price` | Update the price by product name, with `name` and `price` in the request body. |
| DELETE | `/products/{product_id}` | Delete a product by ID. |

GET, PATCH, and DELETE return HTTP 404 when no matching product exists. POST and PATCH require a name of at least two characters and a positive price. POST also requires non-negative stock. SQL queries use parameters through psycopg.

## Local setup

The database schema and initialization scripts are not included yet. The API expects an existing PostgreSQL database named `pos_system` with the original `products` table. A fresh clone cannot run database-backed requests until that database has been set up.

With Python 3 installed:

```sh
git clone https://github.com/amer-salkovic/pos-backend.git
cd pos-backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The code connects with `psycopg.connect(dbname="pos_system")`; your local PostgreSQL connection settings must allow that connection. Once the database is ready, run:

```sh
uvicorn api:app --reload
```

The API runs at [http://127.0.0.1:8000](http://127.0.0.1:8000), with interactive documentation at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

`main.py` is a separate terminal script for searching products by part of their name (`python main.py`). It uses the same database.

## Status

The project is still in development. Automated tests are not included yet.
