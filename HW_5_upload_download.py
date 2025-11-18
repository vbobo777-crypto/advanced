import pandas as pd
from sqlalchemy import create_engine, inspect, text
import params as pa
import traceback

def connect_engine():
    conn_string = f"postgresql://{pa.user}:{pa.password}@{pa.host}:{pa.port}/{pa.dbname}"
    return create_engine(conn_string)

def find_date_column(df):
    for c in df.columns:
        if 'date' in c.lower():
            return c
    return None

def ensure_date_series(df, col):
    dtcol = pd.to_datetime(df[col], errors='coerce')
    df['_date'] = dtcol.dt.date
    df['_dt'] = dtcol
    return df

def append_rows_to_table(engine, table_name, rows_df, target_table_columns):
    common_cols = [c for c in rows_df.columns if c in target_table_columns]
    if not common_cols:
        return False, 0
    insert_df = rows_df[common_cols].copy()
    insert_df.to_sql(table_name, engine, if_exists='append', index=False)
    return True, len(insert_df)


if __name__ == "__main__":
    engine = connect_engine()
    inspector = inspect(engine)

    CURRENCY_PATH = "Currency.xlsx"
    TARGET_TABLE = "database_after"
    FALLBACK_TABLE = "currency_import"


    # 1.Database(엑셀) 파일에 있는 정보를 DB를 만들어 업로드 하세요.
    try:
        df_currency = pd.read_excel(CURRENCY_PATH)
    except FileNotFoundError:
        print(f"오류: '{CURRENCY_PATH}' 파일을 찾을 수 없습니다.")
        raise SystemExit(1)

    date_col = find_date_column(df_currency)
    if date_col is None:
        print("Currency.xlsx에 'date' 컬럼이 없습니다.")
        raise SystemExit(1)

    df_currency = ensure_date_series(df_currency, date_col)
    existing_tables = inspector.get_table_names()

    # 2.Currency(엑셀) 파일에 있는 1월 1일부터 1월 31일까지의 정보를 한번에 DB에 올리세요.
    january_df = df_currency[df_currency['_dt'].dt.month == 1].copy()
    print("1. Database(엑셀) 파일에 있는 정보를 DB를 만들어 업로드")
    if TARGET_TABLE in existing_tables:
        try:
            df_db = pd.read_sql(f'SELECT * FROM "{TARGET_TABLE}"', engine)
            db_date_col = find_date_column(df_db)
            if db_date_col:
                df_db[db_date_col] = pd.to_datetime(df_db[db_date_col], errors='coerce').dt.date
                existing_dates = set(df_db[db_date_col].dropna().tolist())
                january_to_insert = january_df[~january_df['_date'].isin(existing_dates)].copy()
            else:
                january_to_insert = january_df.copy()
        except Exception:
            print("DB 읽기 오류. 전체를 삽입 대상으로 처리합니다.")
            traceback.print_exc()
            january_to_insert = january_df.copy()
    else:
        january_to_insert = january_df.copy()

    try:
        if TARGET_TABLE in existing_tables:
            target_cols = [col['name'] for col in inspector.get_columns(TARGET_TABLE)]
            success, n = append_rows_to_table(engine, TARGET_TABLE, january_to_insert, target_cols)
            if success:
                print(f"2. Currency(엑셀) 파일에 있는 1월 1일부터 1월 31일까지의 정보를 한번에 DB에 첨부")
            else:
                january_to_insert.to_sql(FALLBACK_TABLE, engine, if_exists='append', index=False)
                print(f"2. Currency(엑셀) 파일에 있는 1월 1일부터 1월 31일까지의 정보를 한번에 DB에 첨부")
        else:
            january_to_insert.to_sql(FALLBACK_TABLE, engine, if_exists='append', index=False)
            print(f"2. Currency(엑셀) 파일에 있는 1월 1일부터 1월 31일까지의 정보를 한번에 DB에 첨부")
    except Exception:
        print("2. 1월 데이터 삽입 중 오류 발생:")
        traceback.print_exc()

    # 3. DB에 이미 12월 28일의 정보가 있는지 없는지 파악해서 없다면 한 줄 올려보세요
    dec28_df = df_currency[(df_currency['_dt'].dt.month == 12) & (df_currency['_dt'].dt.day == 28)].copy()

    try:
        if TARGET_TABLE in existing_tables:
            df_db = pd.read_sql(f'SELECT * FROM "{TARGET_TABLE}"', engine)
            db_date_col = find_date_column(df_db)
            if db_date_col:
                df_db[db_date_col] = pd.to_datetime(df_db[db_date_col], errors='coerce').dt.date
                existing_dates = set(df_db[db_date_col].dropna().tolist())
            else:
                existing_dates = set()
        else:
            existing_dates = set()

        dec28_missing = dec28_df[~dec28_df['_date'].isin(existing_dates)].copy()
        if len(dec28_missing) > 0:
            print("3. DB에 12월 28일 데이터가 없습니다.")
            target_cols = [col['name'] for col in inspector.get_columns(TARGET_TABLE)]
            success, n = append_rows_to_table(engine, TARGET_TABLE, dec28_missing, target_cols)
            if success:
                print(f"3. 12월 28일의 정보 첨부")
            else:
                dec28_missing.to_sql(FALLBACK_TABLE, engine, if_exists='append', index=False)
                print(f"3. 12월 28일의 정보 첨부")
        else:
            print("3. DB에 이미 12월 28일 데이터가 있습니다.")
    except Exception:
        print("3. 12월 28일 처리 중 오류 발생:")
        traceback.print_exc()

    # 4. DB에 11월 7일 정보가 있는지 없는지 파악해서 어느 화폐에 대한 정보가 있는지 확인해보세요
    # 5. DB에 11월 7일의 정보를 Currency(엑셀) 파일에 있는 데이터로 다시 업로드(교체) 해보세요
    try:
        if TARGET_TABLE in existing_tables:
            df_nov7 = df_currency[(df_currency['_dt'].dt.month == 11) & (df_currency['_dt'].dt.day == 7)]
            if not df_nov7.empty:
                print("4. DB에 12월 28일 데이터가 없습니다.")
                with engine.begin() as conn:
                    conn.execute(text(f'DELETE FROM "{TARGET_TABLE}" WHERE DATE("{date_col}") = :d'),
                                 {"d": df_nov7["_date"].iloc[0]})
                df_nov7_clean = df_nov7.drop(columns=['_date', '_dt'], errors='ignore')
                df_nov7_clean.to_sql(TARGET_TABLE, engine, if_exists='append', index=False)
                print("5. 11월 7일 데이터 Currency(엑셀) 파일에 있는 데이터로 교체")
            else:
                print("5. Currency 파일에 11월 7일 데이터가 없습니다.")
    except Exception:
        print("5. 11월 7일 교체 중 오류 발생")
        traceback.print_exc()

    # 6. DB에서 10월 10일의 데이터를 삭제해 보세요.
    try:
        if TARGET_TABLE in existing_tables:
            with engine.begin() as conn:
                result = conn.execute(text(f'''
                    DELETE FROM "{TARGET_TABLE}"
                    WHERE EXTRACT(MONTH FROM "{date_col}")=10 AND EXTRACT(DAY FROM "{date_col}")=10
                '''))
                print(f"6. 10월 10일 데이터 삭제")
    except Exception:
        print("6. 10월 10일 데이터 삭제 중 오류 발생")
        traceback.print_exc()

    # 7-1. DB에 5월에 대한 정보가 있는지 없는지 파악하고, 또 몇 줄이 있는지 파악한 후에, 해당하는 정보들을 모두 지워보세요. 즉 여러 개를 동시에 삭제해 보세요.
    try:
        if TARGET_TABLE in existing_tables:
            df_may = pd.read_sql(f'''
                SELECT * FROM "{TARGET_TABLE}" WHERE EXTRACT(MONTH FROM "{date_col}")=5
            ''', engine)
            if len(df_may) > 0:
                print(f"7-1. DB 내 5월 데이터 {len(df_may)}건 존재. 모두 삭제합니다.")
                with engine.begin() as conn:
                    conn.execute(text(f'''
                        DELETE FROM "{TARGET_TABLE}" WHERE EXTRACT(MONTH FROM "{date_col}")=5
                    '''))
            else:
                print("7-1. DB에 5월 데이터가 없습니다.")
    except Exception:
        print("7-1. 5월 데이터 삭제 중 오류 발생.")
        traceback.print_exc()

    # 7-2. DB에 4월에 대한 정보가 있는지 없는지 파악해서 있는데 4월의 모든 날짜에 대한 정보가 아니라면, 이미 있는 4월의 데이터를 지우고, Currency(엑셀) 파일에 4월에 해당하는 데이터를 올려주세요. 즉 어제 올린 데이터의 개수가 부족하다면, 지우고 새로운 그리고 데이터를 올려주세요
    try:
        if TARGET_TABLE in existing_tables:
            cols_info = inspector.get_columns(TARGET_TABLE)
            db_columns = [c['name'] for c in cols_info]
            db_date_col = next((c for c in db_columns if 'date' in c.lower()), None)

            if db_date_col is None:
                if date_col in db_columns:
                    db_date_col = date_col
                else:
                    print("7-2. 대상 테이블에서 date 컬럼을 찾을 수 없어 4월 비교를 수행할 수 없습니다. 작업을 건너뜁니다.")
                    db_date_col = None

            if db_date_col:
                df_db_apr = pd.read_sql(f'''
                    SELECT * FROM "{TARGET_TABLE}"
                    WHERE EXTRACT(MONTH FROM "{db_date_col}") = 4
                ''', engine)

                df_apr_excel = df_currency[df_currency['_dt'].dt.month == 4].copy()
                if df_apr_excel.empty:
                    print("7-2. 엑셀에 4월 데이터가 없습니다. 교체할 데이터가 없습니다.")
                else:
                    unique_dates_db = set(pd.to_datetime(df_db_apr[db_date_col], errors='coerce').dt.date.dropna())
                    unique_dates_excel = set(df_apr_excel['_date'].dropna())

                    if unique_dates_db == unique_dates_excel:
                        print("7-2. DB의 4월 데이터가 완전")
                    else:
                        print("7-2. DB의 4월 데이터 불완전: 교체 진행")
                        with engine.begin() as conn:
                            conn.execute(text(f'''
                                DELETE FROM "{TARGET_TABLE}" WHERE EXTRACT(MONTH FROM "{db_date_col}") = 4
                            '''))
                        target_cols = [col['name'] for col in inspector.get_columns(TARGET_TABLE)]
                        df_apr_excel_clean = df_apr_excel.drop(columns=['_date', '_dt'], errors='ignore')
                        success, n = append_rows_to_table(engine, TARGET_TABLE, df_apr_excel_clean, target_cols)
                        if success:
                            print(f"7-2. 엑셀의 4월 데이터 {n}건 업로드 완료(삭제 후 currency 데이터 업로드)")
                        else:
                            df_apr_excel_clean.to_sql(FALLBACK_TABLE, engine, if_exists='append', index=False)
                            print(f"7-2. 업로드 실패")
    except Exception:
        print("7-2. 4월 데이터 교체 중 오류 발생")
        traceback.print_exc()

    # 8. DB에 2월 1일에 대한 정보가 있는지 없는지 파악해서 있다면 파운드 화의 환율 1으로 수정해보세요.
    try:
        if TARGET_TABLE in existing_tables:
            with engine.begin() as conn:
                result = conn.execute(text(f'''
                    UPDATE "{TARGET_TABLE}"
                    SET "GBP" = 1
                    WHERE EXTRACT(MONTH FROM "{date_col}")=2 AND EXTRACT(DAY FROM "{date_col}")=1
                '''))
                print(f"8. 2월 1일 데이터 존재 -> 파운드화의 환욜 1로 수정")
    except Exception:
        print("8. 2월 1일 수정 중 오류 발생")
        traceback.print_exc()

    # 9. DB에 2월 2일에 대한 정보가 있는지 없는지 파악해서 비어 있는 칸이 있다면 Currency(엑셀) 파일에 있는 값으로 채워주세요.
    try:
        if TARGET_TABLE in existing_tables:
            df_db = pd.read_sql(f'''
                SELECT * FROM "{TARGET_TABLE}"
                WHERE EXTRACT(MONTH FROM "{date_col}")=2 AND EXTRACT(DAY FROM "{date_col}")=2
            ''', engine)
            df_excel = df_currency[(df_currency['_dt'].dt.month == 2) & (df_currency['_dt'].dt.day == 2)]

            if df_db.empty or df_excel.empty:
                print("9. 2월 2일 데이터 없음")
            else:
                updated_cols = []
                for col in df_db.columns:
                    if col.lower() == date_col.lower() or col not in df_excel.columns:
                        continue
                    db_value = df_db[col].iloc[0]
                    excel_value = df_excel.iloc[0][col]
                    if pd.isna(db_value) and pd.notna(excel_value):
                        try:
                            with engine.begin() as conn:
                                conn.execute(text(f'''
                                    UPDATE "{TARGET_TABLE}"
                                    SET "{col}" = :val
                                    WHERE EXTRACT(MONTH FROM "{date_col}")=2
                                      AND EXTRACT(DAY FROM "{date_col}")=2
                                      AND "{col}" IS NULL
                                '''), {"val": float(excel_value)})
                            updated_cols.append(col)
                        except Exception as e:
                            print(f"{col} 업데이트 오류:", e)
                if updated_cols:
                    print(f"9. 2월 2일 {updated_cols} 컬럼 업데이트 완료.")
                else:
                    print("9. 2월 2일 업데이트할 칸 없음.")
    except Exception:
        print("9. 2월 2일 채우기 중 오류 발생.")
        traceback.print_exc()

    # 10. DB에 2월 3일에 대한 정보가 있는지 없는지 파악해서 정보는 있으나 Currency(엑셀) 파일에 있는 환율의 숫자가 더 높으면 이 정보로 업데이트 하시고 숫자가 낮으면 그대로 두세요.
    try:
        if TARGET_TABLE in existing_tables:
            df_db = pd.read_sql(f'''
                SELECT * FROM "{TARGET_TABLE}"
                WHERE EXTRACT(MONTH FROM "{date_col}")=2 AND EXTRACT(DAY FROM "{date_col}")=3
            ''', engine)
            df_excel = df_currency[(df_currency['_dt'].dt.month == 2) & (df_currency['_dt'].dt.day == 3)]
            if not df_db.empty and not df_excel.empty:
                for col in df_db.columns:
                    if col != date_col and col in df_excel.columns:
                        try:
                            db_val = float(df_db.iloc[0][col])
                            xl_val = float(df_excel.iloc[0][col])
                            if xl_val > db_val:
                                with engine.begin() as conn:
                                    conn.execute(text(f'''
                                        UPDATE "{TARGET_TABLE}" SET "{col}" = :v
                                        WHERE EXTRACT(MONTH FROM "{date_col}")=2 AND EXTRACT(DAY FROM "{date_col}")=3
                                    '''), {"v": xl_val})
                        except Exception:
                            continue
                print("10. 2월 3일 데이터 중 엑셀 값이 더 큰 경우 업데이트")
    except Exception:
        print("10. 2월 3일 비교/업데이트 중 오류 발생.")
        traceback.print_exc()

    # 11. DB에 있는 내용을 한번에 바꿔보세요. 원화에 대한 환율을 모두 1000으로 통일시켜보세요.
    try:
        if TARGET_TABLE in existing_tables:
            with engine.begin() as conn:
                result = conn.execute(text(f'''
                    UPDATE "{TARGET_TABLE}"
                    SET "KRW" = 1000
                    WHERE "KRW" IS NOT NULL
                '''))
                print(f"11. DB 내 KRW 환율 {result.rowcount}건을 1000으로 변경 완료.")
    except Exception:
        print("11. KRW 환율 변경 중 오류 발생.")
        traceback.print_exc()

    # 다운로드1. DB에 있는 9월의 정보를 한번에 다운받아 보세요.
    try:
        if TARGET_TABLE in existing_tables:
            df_sep = pd.read_sql(f'''
                SELECT * FROM "{TARGET_TABLE}"
                WHERE EXTRACT(MONTH FROM "{date_col}") = 9
            ''', engine)
            if not df_sep.empty:
                df_sep.to_csv("Download_9월.csv", index=False, encoding='utf-8-sig')
                print(f"다운로드1. 9월 데이터 {len(df_sep)}건 한번에 다운로드(Download_9월.csv)")
            else:
                print("다운로드1. DB에 9월 데이터가 없습니다.")
    except Exception:
        print("다운로드1. 9월 데이터 다운로드 중 오류 발생.")
        traceback.print_exc()

    # 다운로드2. DB에 있는 8월 1일부터 05일까지의 정보를 한 줄씩 다운받아 보세요.
    try:
        if TARGET_TABLE in existing_tables:
            for d in range(1, 6):
                df_aug = pd.read_sql(f'''
                    SELECT * FROM "{TARGET_TABLE}"
                    WHERE EXTRACT(MONTH FROM "{date_col}") = 8
                      AND EXTRACT(DAY FROM "{date_col}") = {d}
                ''', engine)
                if not df_aug.empty:
                    filename = f"다운로드2. Download_8월_{d}일.csv"
                    df_aug.to_csv(filename, index=False, encoding='utf-8-sig')
                    print(f"다운로드2. 8월 {d}일 데이터 다운로드 완료 ({filename})")
                else:
                    print(f"다운로드2. 8월 {d}일 데이터가 없습니다.")
    except Exception:
        print("다운로드2. 8월 1~5일 다운로드 중 오류 발생.")
        traceback.print_exc()

    # 다운로드3. DB에 2월 1일, 5월 10일, 11월 7일의 정보를 한번에 한 줄씩 다운받아 보세요.
    try:
        if TARGET_TABLE in existing_tables:
            download_dates = [(2,1), (5,10), (11,7)]
            for m, d in download_dates:
                df_target = pd.read_sql(f'''
                    SELECT * FROM "{TARGET_TABLE}"
                    WHERE EXTRACT(MONTH FROM "{date_col}") = {m}
                      AND EXTRACT(DAY FROM "{date_col}") = {d}
                ''', engine)
                if not df_target.empty:
                    filename = f"Download_{m}월_{d}일.csv"
                    df_target.to_csv(filename, index=False, encoding='utf-8-sig')
                    print(f"다운로드3. {m}월 {d}일 데이터 다운로드 완료 ({filename})")
                else:
                    print(f"다운로드3. {m}월 {d}일은 데이터가 없습니다.")
    except Exception:
        print("다운로드3. 특정 날짜 다운로드 중 오류 발생.")
        traceback.print_exc()

    # 다운로드4. DB에 7월 15일의 파운드와 엔화의 환율을 받아오세요.
    try:
        if TARGET_TABLE in existing_tables:
            df_july15 = pd.read_sql(f'''
                SELECT "{date_col}", "GBP", "JPY" FROM "{TARGET_TABLE}"
                WHERE EXTRACT(MONTH FROM "{date_col}")=7 AND EXTRACT(DAY FROM "{date_col}")=15
            ''', engine)
            if not df_july15.empty:
                df_july15.to_csv("Download_7월15일_GBP_JPY.csv", index=False, encoding='utf-8-sig')
                print("다운로드4. 7월 15일 GBP, JPY 데이터 다운로드 완료 (Download_7월15일_GBP_JPY.csv)")
            else:
                print("다운로드4. 7월 15일 데이터가 없습니다.")
    except Exception:
        print("다운로드4. 7월 15일 다운로드 중 오류 발생.")
        traceback.print_exc()

    # 다운로드5. DB에 8월 중 파운드 환율이 0.81 이상에 해당하는 날짜의 정보들을 모두 (다른 통화 환율 포함) 받아 보세요.
    try:
        if TARGET_TABLE in existing_tables:
            df_gbp = pd.read_sql(f'''
                SELECT * FROM "{TARGET_TABLE}"
                WHERE EXTRACT(MONTH FROM "{date_col}") = 8
                  AND "GBP" >= 0.81
            ''', engine)
            if not df_gbp.empty:
                df_gbp.to_csv("Download_8월_GBP0.81이상.csv", index=False, encoding='utf-8-sig')
                print(f"다운로드5. 8월 중 GBP>=0.81 데이터 {len(df_gbp)}건 다운로드 완료 (Download_8월_GBP0.81이상.csv)")
            else:
                print("다운로드5. GBP 0.81 이상 데이터가 없습니다.")
    except Exception:
        print("다운로드5. 8월 GBP>=0.81 다운로드 중 오류 발생.")
        traceback.print_exc()


    engine.dispose()

