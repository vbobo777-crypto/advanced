# pg_diag.py
import psycopg2, traceback, socket
DB_HOST="localhost"
DB_PORT=5433
DB_NAME="homeworkDB"
DB_USER="postgres"
DB_PASS="postgres"

print("=== TCP level test ===")
try:
    s = socket.create_connection((DB_HOST, DB_PORT), timeout=3)
    s.close()
    print("TCP OK:", DB_HOST, DB_PORT)
except Exception as e:
    print("TCP FAILED:", repr(e))

print("\n=== psycopg2 connect test ===")
try:
    conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER, password=DB_PASS, connect_timeout=5)
    print("psycopg2 CONNECT OK")
    conn.close()
except Exception as e:
    print("psycopg2 CONNECT FAILED (repr):", repr(e))
    print("\n--- traceback ---")
    traceback.print_exc()