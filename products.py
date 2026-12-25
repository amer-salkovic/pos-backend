def get_product_by_name(cur, name):
    sql = """
        SELECT price, stock
        FROM products
        WHERE LOWER(name) = LOWER(%s);
    """
    cur.execute(sql, (name,))
    return cur.fetchone()


def add_product(cur, name, price, stock):
    sql = """
        INSERT INTO products (name, price, stock)
        VALUES (%s, %s, %s);
    """
    cur.execute(sql, (name, price, stock))


def update_product_price(cur, name, price):
    sql = "UPDATE products SET price = %s WHERE name = %s;"
    cur.execute(sql, (price, name))
    return cur.rowcount


def delete_product(cur, product_id):
    sql = "DELETE FROM products WHERE id = %s;"
    cur.execute(sql, (product_id,))
    return cur.rowcount


def _row_to_product(row):
    return {
        "id": row[0],
        "name": row[1],
        "price": row[2],
        "stock": row[3]
    }


def get_all_products(cur):
    sql = "SELECT id, name, price, stock FROM products;"
    cur.execute(sql)

    return [_row_to_product(row) for row in cur.fetchall()]


def get_product_by_id(cur, product_id):
    sql = """
        SELECT id, name, price, stock
        FROM products
        WHERE id = %s;
    """
    cur.execute(sql, (product_id,))

    row = cur.fetchone()

    if row is None:
        return None

    return _row_to_product(row)


def get_products_by_price_range(cur, min_price, max_price):
    sql = """
        SELECT id, name, price, stock
        FROM products
        WHERE price BETWEEN %s AND %s;
    """
    cur.execute(sql, (min_price, max_price))

    return [_row_to_product(row) for row in cur.fetchall()]



def decrease_stock(cur, product_id, quantity):
    sql = """
             UPDATE products
             SET stock = stock - %s
             WHERE id = %s AND stock >= %s;
    """
    cur.execute(sql, (quantity, product_id, quantity))
    return cur.rowcount

def increase_stock(cur, product_id, quantity):
    sql = """
             UPDATE products
             SET stock = stock + %s
             WHERE id = %s;
    """
    cur.execute(sql, (quantity, product_id))
    return cur.rowcount

def add_stock_movement(cur, product_id, movement_type, quantity):
    sql = """
        INSERT INTO stock_movements (product_id, movement_type, quantity)
        VALUES (%s, %s, %s);
    """
    cur.execute(sql, (product_id, movement_type, quantity))
    return cur.rowcount

def get_stock_movements(cur, product_id, limit, offset):
    sql = """
        SELECT id, product_id, movement_type, quantity, created_at
        FROM stock_movements
        WHERE product_id = %s
        ORDER BY created_at DESC, id DESC
        LIMIT %s OFFSET %s;
    """
    cur.execute(sql, (product_id, limit, offset))
    rows = cur.fetchall()
    result = []
    for row in rows:
        result.append({
            "id": row[0],
            "product_id": row[1],
            "movement_type": row[2],
            "quantity": row[3],
            "created_at": row[4]
        })
    return result

def get_stock_summary(cur, product_id):
    sql = """
        SELECT
    COALESCE(
        SUM(
            CASE
                WHEN movement_type = 'IN' THEN quantity
                ELSE 0
            END
        ), 0
    ) AS total_in,

    COALESCE(
        SUM(
            CASE
                WHEN movement_type = 'OUT' THEN quantity
                ELSE 0
            END
        ), 0
    ) AS total_out

FROM stock_movements
WHERE product_id = %s;
    """
    cur.execute(sql, (product_id,))
    row = cur.fetchone()
    return {
     "product_id": product_id,
     "total_in": row[0],
     "total_out": row[1],
     "net_change": row[0] - row[1]
    }