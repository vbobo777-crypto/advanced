import pandas as pd
import params as pa
from sqlalchemy import create_engine, text
from datetime import date


def connect_engine():
    conn_string = f"postgresql://{pa.user}:{pa.password}@{pa.host}:{pa.port}/{pa.dbname}"
    engine = create_engine(conn_string)
    return engine


def load_clean_excel(excel_path):
    try:
        df_raw = pd.read_excel(excel_path)
    except FileNotFoundError:
        print(f"오류: '{excel_path}' 파일을 찾을 수 없습니다.")
        return None

    date_col = next((c for c in df_raw.columns if 'date' in c.lower()), df_raw.columns[0])
    currency_cols = [c for c in df_raw.columns if c != date_col]
    df_long = df_raw.melt(id_vars=[date_col], value_vars=currency_cols,
                          var_name='currency_code', value_name='rate')
    df_long = df_long.rename(columns={date_col: 'rate_date'})
    df_long['rate_date'] = pd.to_datetime(df_long['rate_date'], errors='coerce').dt.date
    df_long['currency_code'] = df_long['currency_code'].astype(str).str.strip()
    df_long['rate'] = pd.to_numeric(df_long['rate'], errors='coerce')
    return df_long.dropna(subset=['rate_date', 'rate'])

if __name__ == "__main__":
    DATABASE_EXCEL_PATH = "Database.xlsx"
    DATABASE_TABLE_NAME = "database_hw"
    TABLE_NAME = "currency_rates_all_steps"
    EXCEL_PATH = "Currency.xlsx"
    TARGET_YEAR = 2025
    # Step 1: Database(엑셀) 파일에 있는 정보를 DB를 만들어 업로드 하세요.
    engine = connect_engine()
    try:
        df_database = pd.read_excel(DATABASE_EXCEL_PATH)
        df_database.to_sql(DATABASE_TABLE_NAME, engine, if_exists='replace', index=False)
        print(f"Step 1: '{DATABASE_TABLE_NAME}' 테이블에 데이터 업로드 \n")
    except FileNotFoundError:
        print(f"오류: '{DATABASE_EXCEL_PATH}' 파일을 찾을 수 없습니다.")

    df_original = load_clean_excel(EXCEL_PATH)

    if df_original is not None:
        df_original.to_sql(TABLE_NAME, engine, if_exists='replace', index=False)
        print(f"'{TABLE_NAME}' 테이블 초기화\n")

        with engine.connect() as conn:
            print("데이터베이스 수정 작업 시작\n")

            # Step 2: Currency(엑셀) 파일에 있는 1월 1일부터 1월 31일까지의 정보를 한번에 DB에 올리세요.
            conn.execute(text(f"DELETE FROM {TABLE_NAME} WHERE EXTRACT(MONTH FROM rate_date) = 1;"))
            df_jan = df_original[df_original['rate_date'].apply(lambda d: d.month == 1)]
            if not df_jan.empty:
                df_jan.to_sql(TABLE_NAME, con=engine, if_exists='append', index=False)
                print(f"Step 2: 1월 데이터 {len(df_jan)}줄을 DB에 업로드 완료.\n")
            else:
                print("Step 2: 원본 엑셀에 1월 데이터가 없습니다.\n")

            # Step 3: DB에 이미 12월 28일의 정보가 있는지 없는지 파악해서 없다면 한 줄 올려보세요
            d_1228 = date(TARGET_YEAR, 12, 28)
            count_1228 = conn.execute(text(f"SELECT COUNT(*) FROM {TABLE_NAME} WHERE rate_date = '{d_1228}';")).scalar()
            if count_1228 == 0:

                conn.execute(
                    text(f"INSERT INTO {TABLE_NAME} (rate_date, currency_code, rate) VALUES ('{d_1228}', 'USD', 1.0);"))
                print("Step 3: 12-28 데이터가 없어 placeholder를 추가")
            else:
                print("Step 3: 12-28 데이터 존재")


            # Step 4: DB에 11월 7일 정보가 있는지 없는지 파악해서 어느 화폐에 대한 정보가 있는지 확인해보세요
            d_1107 = date(TARGET_YEAR, 11, 7)
            before_df = pd.read_sql(text(f"SELECT currency_code, rate FROM {TABLE_NAME} WHERE rate_date = '{d_1107}'"),
                                    conn)
            print("Step 4: 11월 7일 정보 존재 -> 확인: 11-07 rows:\n", before_df, "\n")


            # Step 5: DB에 11월 7일의 정보를 Currency(엑셀) 파일에 있는 데이터로 다시 업로드(교체) 해보세요
            conn.execute(text(f"DELETE FROM {TABLE_NAME} WHERE rate_date = '{d_1107}';"))
            df_1107 = df_original[df_original['rate_date'] == d_1107]
            if not df_1107.empty:
                df_1107.to_sql(TABLE_NAME, engine, if_exists='append', index=False)
            print("Step 5: 11월 7일 데이터 교체\n")

            # Step 6: DB에서 10월 10일의 데이터를 삭제해 보세요.
            d_1010 = date(TARGET_YEAR, 10, 10)
            conn.execute(text(f"DELETE FROM {TABLE_NAME} WHERE rate_date = '{d_1010}';"))
            print("Step 6: 10월 10일 데이터 삭제\n")

            # #1 Step7: DB에 5월에 대한 정보가 있는지 없는지 파악하고, 또 몇 줄이 있는지 파악한 후에, 해당하는 정보들을 모두 지워보세요. 즉 여러 개를 동시에 삭제해 보세요.
            may_count = conn.execute(
                text(f"SELECT COUNT(*) FROM {TABLE_NAME} WHERE EXTRACT(MONTH FROM rate_date) = 5;")).scalar()
            if may_count > 0:
                print(f"#1 Step7: DB에서 5월 데이터 {may_count}줄 존재, 전체 삭제")
                conn.execute(text(f"DELETE FROM {TABLE_NAME} WHERE EXTRACT(MONTH FROM rate_date) = 5;"))
            else:
                print("#1 Step7: DB에 5월 데이터가 존재하지 않습니다.")

            # #2 Step7: DB에 4월에 대한 정보가 있는지 없는지 파악해서 있는데 4월의 모든 날짜에 대한 정보가 아니라면, 이미 있는 4월의 데이터를 지우고, Currency(엑셀) 파일에 4월에 해당하는 데이터를 올려주세요. 즉 어제 올린 데이터의 개수가 부족하다면, 지우고 새로운 그리고 데이터를 올려주세요.
            db_apr_count = conn.execute(
                text(f"SELECT COUNT(*) FROM {TABLE_NAME} WHERE EXTRACT(MONTH FROM rate_date) = 4;")).scalar()
            excel_apr_count = len(df_original[df_original['rate_date'].apply(lambda d: d.month == 4)])

            print(f"#2 Step7: DB 4월 데이터 {db_apr_count}줄, 원본 엑셀 4월 데이터 {excel_apr_count}줄.")
            if 0 < db_apr_count < excel_apr_count:
                print(f"-> 데이터 개수가 부족하여 기존 {db_apr_count}줄을 삭제하고 새 데이터로 교체합니다.")
                conn.execute(text(f"DELETE FROM {TABLE_NAME} WHERE EXTRACT(MONTH FROM rate_date) = 4;"))
                df_apr = df_original[df_original['rate_date'].apply(lambda d: d.month == 4)]
                df_apr.to_sql(TABLE_NAME, engine, if_exists='append', index=False)
            else:
                print("-> 데이터가 없거나, 개수가 충분하여 교체하지 않습니다.\n")

            # Step 8: DB에 2월 1일에 대한 정보가 있는지 없는지 파악해서 있다면 파운드 화의 환율 1으로 수정해보세요.
            d_0201 = date(TARGET_YEAR, 2, 1)
            conn.execute(
                text(f"UPDATE {TABLE_NAME} SET rate = 1.0 WHERE rate_date = '{d_0201}' AND currency_code = 'GBP';"))
            print("Step 8: 2월 1일 GBP 환율 수정\n")

            # Step 9: DB에 2월 2일에 대한 정보가 있는지 없는지 파악해서 비어 있는 칸이 있다면 Currency(엑셀) 파일에 있는 값으로 채워주세요.
            d_0202 = date(TARGET_YEAR, 2, 2)
            rows_to_fill = pd.read_sql(
                text(f"SELECT * FROM {TABLE_NAME} WHERE rate_date = '{d_0202}' AND rate IS NULL;"), conn)
            filled_count = 0
            for idx, row in rows_to_fill.iterrows():
                original_rate = df_original[
                    (df_original['rate_date'] == d_0202) & (df_original['currency_code'] == row['currency_code'])][
                    'rate'].values[0]
                conn.execute(text(
                    f"UPDATE {TABLE_NAME} SET rate = {original_rate} WHERE rate_date = '{d_0202}' AND currency_code = '{row['currency_code']}';"))
                filled_count += 1
            print(f"Step 9: 2월 2일의 NULL 값 {filled_count}개를 채웠습니다.\n")

            # Step 10: DB에 2월 3일에 대한 정보가 있는지 없는지 파악해서 정보는 있으나 Currency(엑셀) 파일에 있는 환율의 숫자가 더 높으면 이 정보로 업데이트 하시고 숫자가 낮으면 그대로 두세요.
            d_0203 = date(TARGET_YEAR, 2, 3)
            db_rows_0203 = pd.read_sql(text(f"SELECT * FROM {TABLE_NAME} WHERE rate_date = '{d_0203}';"), conn)
            updated_count = 0
            for idx, row in db_rows_0203.iterrows():
                original_rate = df_original[
                    (df_original['rate_date'] == d_0203) & (df_original['currency_code'] == row['currency_code'])][
                    'rate'].values[0]
                if original_rate > row['rate']:
                    conn.execute(text(
                        f"UPDATE {TABLE_NAME} SET rate = {original_rate} WHERE rate_date = '{d_0203}' AND currency_code = '{row['currency_code']}';"))
                    updated_count += 1
            print(f"Step 10: 2월 3일 데이터 중 {updated_count}개를 업데이트\n")

            # Step 11: 11. DB에 있는 내용을 한번에 바꿔보세요. 원화에 대한 환율을 모두 1000으로 통일시켜보세요.
            conn.execute(text(f"UPDATE {TABLE_NAME} SET rate = 1000.0 WHERE currency_code = 'KRW';"))
            print("Step 11: 모든 KRW 환율 수정\n")

            conn.commit()  # 모든 변경사항을 DB에 최종 저장

        print("모든 DB 수정 작업 완료")
        engine.dispose()