import pandas as pd
import params as pa
from sqlalchemy import create_engine


def connect_engine():
    """DB 연결 엔진을 생성하는 함수"""
    conn_string = f"postgresql://{pa.user}:{pa.password}@{pa.host}:{pa.port}/{pa.dbname}"
    engine = create_engine(conn_string)
    return engine


if __name__ == "__main__":
    TABLE_NAME = "database_before"
    EXCEL_PATH = "Database.xlsx"

    engine = connect_engine()

    try:
        # 1. Database.xlsx 파일을 바로 읽어옵니다.
        df_database = pd.read_excel(EXCEL_PATH)

        # 2. 'database_before' 테이블로 DB에 저장합니다.
        df_database.to_sql(TABLE_NAME, engine, if_exists='replace', index=False)
        print(f" '{TABLE_NAME}' 테이블 생성 및 데이터 업로드 완료.")

    except FileNotFoundError:
        print(f" 오류: '{EXCEL_PATH}' 파일을 찾을 수 없습니다.")

    TABLE_NAME = "database_after"
    EXCEL_PATH = "Database.xlsx"

    engine = connect_engine()

    try:
        df_database = pd.read_excel(EXCEL_PATH)

        df_database.to_sql(TABLE_NAME, engine, if_exists='replace', index=False)
        print(f" '{TABLE_NAME}' 테이블 생성 및 데이터 업로드 완료.")

    except FileNotFoundError:
        print(f" 오류: '{EXCEL_PATH}' 파일을 찾을 수 없습니다.")

    engine.dispose()
