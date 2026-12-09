from db import get_connection

conn = get_connection()
cur = conn.cursor()
cur.execute("SELECT current_database();")
print("Connected to:", cur.fetchone()[0])
cur.close()
conn.close()