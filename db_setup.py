import sqlite3

def get_db_connection():
    conn = sqlite3.connect('gourmet.db')
    cursor = conn.cursor()
    return conn, cursor

def create_tables():
    conn, cursor = get_db_connection()
    
    # Customer Table
    cursor.execute(''' 
    CREATE TABLE IF NOT EXISTS customer(
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        username TEXT UNIQUE,
        password TEXT,
        mobilehp TEXT
    )
    ''')

    # Orders Table with Status Column
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS custorder(
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_date TEXT,
        menu_cat TEXT,
        menu_item TEXT,
        total_item INTEGER,
        total_payment REAL,
        status TEXT DEFAULT 'Pending',  
        user_id INTEGER,
        FOREIGN KEY(user_id) REFERENCES customer(user_id)
    )
    ''')

    conn.commit()
    conn.close()
