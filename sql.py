import sqlite3

# 파일 경로 설정
sql_path = r"C:\Users\82109\Downloads\심설2\database_after.sql"
db_path = r"C:\Users\82109\Downloads\심설2\database_after.db"

# SQLite DB 생성
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# SQL 파일 읽기
# ★ 최종 시도: 'latin-1' 인코딩을 사용하여 모든 바이트를 읽어옵니다.
try:
    with open(sql_path, "r", encoding="latin-1") as f: # <--- 이 부분을 수정합니다.
        sql_script = f.read()
except Exception as e:
    print(f"❌ 파일을 읽는 데 실패했습니다. 오류: {e}")
    conn.close()
    exit(1)


# SQL 스크립트 실행
try:
    cursor.executescript(sql_script)
    conn.commit()
    print("✅ SQL 파일을 SQLite DB로 변환 완료!")
except Exception as e:
    print("❌ 변환 중 오류 발생:", e)
finally:
    conn.close()

print(f"생성된 DB 경로: {db_path}")