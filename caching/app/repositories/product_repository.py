from app.database import get_connection
from psycopg2.extras import RealDictCursor
from decimal import Decimal

def get_product_by_id(product_id: int):
    query = """
        SELECT id, name, price
        FROM products
        WHERE id = %s
    """

    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, (product_id,))
            return cursor.fetchone()


def update_product_price(product_id: int, price: Decimal):
    query = """
        UPDATE products
        SET price = %s
        WHERE id = %s
        RETURNING id, name, price
    """

    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, (price, product_id))
            return cursor.fetchone()