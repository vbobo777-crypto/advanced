import os, pandas as pd
from datetime import date

# 1.Database(엑셀) 파일에 있는 정보를 DB를 만들어 업로드 하세요.
OUT_DIR = "."
CURRENCY_XLSX = "Currency.xlsx"
DATABASE_XLSX = "Database.xlsx"

# load & tidy
df_raw = pd.read_excel(CURRENCY_XLSX, sheet_name=0)
date_col = next((c for c in df_raw.columns if 'date' in c.lower() or 'day' in c.lower()), df_raw.columns[0])
currency_cols = [c for c in df_raw.columns if c != date_col]
df_long = df_raw.melt(id_vars=[date_col], value_vars=currency_cols,
                      var_name='currency_code', value_name='rate')
df_long = df_long.rename(columns={date_col:'rate_date'})
df_long['rate_date'] = pd.to_datetime(df_long['rate_date'], errors='coerce').dt.date
df_long['currency_code'] = df_long['currency_code'].astype(str).str.strip()
df_long['rate'] = pd.to_numeric(df_long['rate'], errors='coerce')
df_long = df_long.dropna(subset=['rate_date']).reset_index(drop=True)

# pick target year robustly (mode year)
years = df_long['rate_date'].apply(lambda d: d.year).value_counts()
target_year = int(years.idxmax()) if not years.empty else date.today().year
print("Using target_year =", target_year)

# simulated DB
currency_rate = df_long.copy()
currency_rate['source'] = 'Currency.xlsx'
currency_rate = currency_rate.sort_values(['rate_date','currency_code']).drop_duplicates(['rate_date','currency_code'], keep='last').reset_index(drop=True)

# 1.Database(엑셀) 파일에 있는 정보를 DB를 만들어 업로드 하세요.
try:
    df_database = pd.read_excel(DATABASE_XLSX)
    print(f"Step1: {DATABASE_XLSX}를 DB(데이터프레임)에 업로드했습니다. 총 {len(df_database)}줄")
except FileNotFoundError:
    print(f"오류: {DATABASE_XLSX} 파일을 찾을 수 없습니다. 스크립트와 같은 폴더에 있는지 확인해주세요.")
    df_database = pd.DataFrame()


def save_snapshot(name):
    path = os.path.join(OUT_DIR, name)
    currency_rate.to_csv(path, index=False)
    print("Saved:", path)


jan_df = currency_rate[currency_rate['rate_date'].apply(lambda d: d.month==1)]
jan_path = os.path.join(OUT_DIR, "hw5_jan1_31_upload.csv")
jan_df.to_csv(jan_path, index=False)
print("Step2: Jan saved rows:", len(jan_df))


d_1228 = date(target_year, 12, 28)
if not any(currency_rate['rate_date']==d_1228):
    rows = df_long[df_long['rate_date']==d_1228]
    if not rows.empty:
        currency_rate = pd.concat([currency_rate, rows], ignore_index=True)
        print("Step3: inserted excel rows for 12-28")
    else:
        currency_rate = pd.concat([currency_rate, pd.DataFrame([{'rate_date':d_1228,'currency_code':'USD','rate':1.0,'source':'manual'}])], ignore_index=True)
        print("Step3: inserted placeholder for 12-28")
else:
    print("Step3: 12-28 exists")

d_1107 = date(target_year,11,7)
print("Step4 11-07 exists BEFORE 11-07 rows:", currency_rate[currency_rate['rate_date']==d_1107][['currency_code','rate']])


excel_1107 = df_long[df_long['rate_date']==d_1107]
if not excel_1107.empty:
    removed = currency_rate[currency_rate['rate_date']==d_1107].shape[0]
    currency_rate = currency_rate[currency_rate['rate_date']!=d_1107].reset_index(drop=True)
    currency_rate = pd.concat([currency_rate, excel_1107.assign(source='Currency.xlsx')], ignore_index=True)
    print("Step5: replaced 11-07 removed:", removed, "added:", excel_1107.shape[0])
else:
    print("Step5: no excel rows to replace for 11-07")

print("AFTER 11-07 rows:", currency_rate[currency_rate['rate_date']==d_1107][['currency_code','rate']])

# Step5 delete 10-10
d_1010 = date(target_year,10,10)
del_count = currency_rate[currency_rate['rate_date']==d_1010].shape[0]
currency_rate = currency_rate[currency_rate['rate_date']!=d_1010].reset_index(drop=True)
print("Step6: deleted rows for 10-10 count:", del_count)


# --- 2번 요청사항 수정: 5월 데이터 확인 및 삭제 로직 강화 ---
# Step6 delete May
may_count = currency_rate['rate_date'].apply(lambda d: d.month==5).sum()
# DB에 5월 데이터가 있는지, 몇 줄 있는지 먼저 확인하고 출력
if may_count > 0:
    print(f"#1 Step7: DB에서 5월 데이터 존재, {may_count}줄을 발견했습니다.")
    # 기존 삭제 로직 실행
    currency_rate = currency_rate[currency_rate['rate_date'].apply(lambda d: d.month!=5)].reset_index(drop=True)
    print(f"5월 데이터 {may_count}줄을 모두 동시에 삭제했습니다.")
else:
    print("#1 Step7: DB에 5월 데이터가 존재하지 않습니다.")


# --- 3번 요청사항 수정: 4월 데이터 확인 및 교체 로직 강화 ---
# Step7 April partial check
db_apr = currency_rate['rate_date'].apply(lambda d: d.month==4).sum()
excel_apr = df_long['rate_date'].apply(lambda d: d.month==4).sum()
# DB에 4월 데이터가 존재하는지 먼저 확인하고 출력
if db_apr > 0:
    print(f"#2 Step7: DB에 4월 데이터가 {db_apr}줄 존재합니다. Excel 원본({excel_apr}줄)과 개수를 비교합니다.")
    # 기존 교체 로직 실행 (개수가 부족할 경우)
    if db_apr < excel_apr:
        print(f" 데이터 개수가 부족하여 기존 {db_apr}줄을 삭제하고 새 데이터로 교체합니다.")
        currency_rate = currency_rate[~currency_rate['rate_date'].apply(lambda d: d.month==4)]
        currency_rate = pd.concat([currency_rate, df_long[df_long['rate_date'].apply(lambda d: d.month==4)].assign(source='Currency.xlsx')], ignore_index=True)
        print("4월 데이터 교체 완료.")
    else:
        print("데이터 개수가 충분하므로 교체하지 않습니다.")
else:
    print("#2 Step7: DB에 4월 데이터가 존재하지 않습니다.")


# Step8 set GBP=1 on Feb1
d_0201 = date(target_year,2,1)
mask = (currency_rate['rate_date']==d_0201) & (currency_rate['currency_code'].str.upper()=='GBP')
cnt = mask.sum()
if cnt>0:
    currency_rate.loc[mask,'rate'] = 1.0
    print("Step8: set GBP=1 on 2/1 rows:", cnt)
else:
    print("Step8: no GBP rows on 2/1")

# Step9 fill 2/2 nulls from excel
d_0202 = date(target_year,2,2)
filled=0
for idx,row in currency_rate[currency_rate['rate_date']==d_0202].iterrows():
    if pd.isna(row['rate']):
        m = df_long[(df_long['rate_date']==d_0202) & (df_long['currency_code']==row['currency_code'])]
        if not m.empty and not pd.isna(m.iloc[0]['rate']):
            currency_rate.at[idx,'rate'] = m.iloc[0]['rate']; filled+=1
print("Step9: filled nulls on 2/2:", filled)

# Step10 update 2/3 if excel>db
d_0203 = date(target_year,2,3)
updated=0
for idx,row in currency_rate[currency_rate['rate_date']==d_0203].iterrows():
    m = df_long[(df_long['rate_date']==d_0203) & (df_long['currency_code']==row['currency_code'])]
    if not m.empty and not pd.isna(m.iloc[0]['rate']) and m.iloc[0]['rate']>row['rate']:
        currency_rate.at[idx,'rate'] = m.iloc[0]['rate']; updated+=1
print("Step10: updated rows on 2/3:", updated)

# Step11 set KRW=1000
krw_cnt = (currency_rate['currency_code'].str.upper()=='KRW').sum()
currency_rate.loc[currency_rate['currency_code'].str.upper()=='KRW','rate'] = 1000.0
print("Step11: set KRW to 1000 for rows:", krw_cnt)

# Save final snapshot
final_name = "hw5_changed_Database.csv"
currency_rate.to_csv(final_name, index=False)
print("Saved final snapshot:", final_name)