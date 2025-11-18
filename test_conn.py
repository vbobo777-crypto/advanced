import psycopg2
import params as pa

try:
    conn = psycopg2.connect(
        host=pa.host,
        port=pa.port,
        dbname=pa.dbname,
        user=pa.user,
        password=pa.password
    )
    print("Connected OK")
    cur = conn.cursor()
    cur.execute("SELECT version();")
    print(cur.fetchone())
    cur.close()
    conn.close()
except Exception as e:
    print("Connection failed:", e)