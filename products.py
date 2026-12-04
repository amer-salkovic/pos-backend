

def get_product_by_name(cur, name):
    sql = 'SELECT products.price, products.stock FROM products WHERE LOWER(products.name) = %s'
    cur.execute(sql, (name.lower(),))
    return cur.fetchone()


def add_product(cur, name, price, stock):
    sql = "INSERT INTO products (name, price, stock) VALUES (%s, %s, %s)"

    cur.execute(sql, (name, price, stock))

def update_product_price(cur, name, price):
    sql ="UPDATE products SET price = %s WHERE name = %s;"
    cur.execute(sql, (price,name))
    return cur.rowcount

def delete_product(cur, product_id):
    sql = "DELETE FROM products WHERE id = %s;"
    cur.execute(sql, (product_id,))
    return cur.rowcount