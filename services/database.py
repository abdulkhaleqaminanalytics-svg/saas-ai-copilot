import sqlite3

def get_db_connection():
    conn = sqlite3.connect("saas_platform.db", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS billing (
                        store_id TEXT, total_tokens INTEGER, total_conversations INTEGER)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS store_orders (
                        order_id TEXT PRIMARY KEY, status TEXT, customer_phone TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS agent_configs (
                        store_id TEXT PRIMARY KEY, store_name TEXT, agent_name TEXT, tone TEXT, fallback_message TEXT)''')
    conn.commit()
    conn.close()

def get_order_status(order_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM store_orders WHERE order_id = ?", (order_id,))
    row = cursor.fetchone()
    conn.close()
    return row['status'] if row else "الطلب غير موجود في النظام."

def update_billing(store_id: str, tokens: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT total_tokens, total_conversations FROM billing WHERE store_id = ?", (store_id,))
    row = cursor.fetchone()
    if row:
        cursor.execute("UPDATE billing SET total_tokens = ?, total_conversations = ? WHERE store_id = ?", 
                       (row['total_tokens'] + tokens, row['total_conversations'] + 1, store_id))
    else:
        cursor.execute("INSERT INTO billing (store_id, total_tokens, total_conversations) VALUES (?, ?, 1)", (store_id, tokens, ))
    conn.commit()
    conn.close()

def get_agent_config(store_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM agent_configs WHERE store_id = ?", (store_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def save_agent_config(store_id: str, config: dict):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''INSERT OR REPLACE INTO agent_configs 
                      (store_id, store_name, agent_name, tone, fallback_message) 
                      VALUES (?, ?, ?, ?, ?)''', 
                   (store_id, config['store_name'], config['agent_name'], config['tone'], config['fallback_message']))
    conn.commit()
    conn.close()

def create_mock_data():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO store_orders (order_id, status, customer_phone) VALUES ('5050', 'مع المندوب للتوصيل', '966599999999')")
    conn.commit()
    conn.close()