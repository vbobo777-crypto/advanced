import pandas as pd
from datetime import date
import os

try:
    df_raw = pd.read_excel("Currency.xlsx", sheet_name=0)
except FileNotFoundError:
    print("오류: Currency.xlsx 파일이 없습니다.")
    exit()

date_col = next((c for c in df_raw.columns if 'date' in c.lower() or 'day' in c.lower()), df_raw.columns[0])
currency_cols = [c for c in df_raw.columns if c != date_col]
df_long = df_raw.melt(id_vars=[date_col], value_vars=currency_cols, var_name='currency_code', value_name='rate')
df_long = df_long.rename(columns={date_col: 'rate_date'})
df_long['rate_date'] = pd.to_datetime(df_long['rate_date'], errors='coerce').dt.date
df_long['currency_code'] = df_long['currency_code'].astype(str).str.strip()
df_long['rate'] = pd.to_numeric(df_long['rate'], errors='coerce')
df_long = df_long.dropna(subset=['rate_date']).reset_index(drop=True)
years = df_long['rate_date'].apply(lambda d: d.year).value_counts()
target_year = int(years.idxmax()) if not years.empty else date.today().year
currency_rate = df_long.copy()
print(f"DB 준비 완료 (기준 연도: {target_year}) \n")


print("1.DB에 있는 9월의 정보를 한번에 다운받아 보세요.")

september_data = currency_rate[currency_rate['rate_date'].apply(lambda d: d.month == 9)]
if not september_data.empty:
    file_path = "problem1_september.csv"
    september_data.to_csv(file_path, index=False)
    print(f"-> 9월 데이터 {len(september_data)}줄을 '{file_path}' 파일로 저장했습니다.\n")
else:
    print("-> 9월 데이터가 존재하지 않습니다.\n")

print("2.DB에 있는 8월 1일부터 05일까지의 정보를 한 줄씩 다운받아 보세요.")
start_date = date(target_year, 8, 1)
end_date = date(target_year, 8, 5)
aug_1_to_5_data = currency_rate[(currency_rate['rate_date'] >= start_date) & (currency_rate['rate_date'] <= end_date)]

if not aug_1_to_5_data.empty:

    output_dir = "problem2_downloads"
    os.makedirs(output_dir, exist_ok=True)

    print(f"-> 총 {len(aug_1_to_5_data)}개의 데이터를 '{output_dir}' 폴더에 한 줄씩 파일로 저장합니다.")
    for index, row in aug_1_to_5_data.iterrows():

        file_name = f"{row['rate_date']}_{row['currency_code']}.csv"
        file_path = os.path.join(output_dir, file_name)

        pd.DataFrame([row]).to_csv(file_path, index=False)
    print("-> 저장 완료\n")
else:
    print("-> 8월 1일~5일 데이터가 존재하지 않습니다.\n")


print("3.DB에 2월 1일, 5월 10일, 11월 7일의 정보를 한번에 한 줄씩 다운받아 보세요.")
target_dates = [date(target_year, 2, 1), date(target_year, 5, 10), date(target_year, 11, 7)]
specific_dates_data = currency_rate[currency_rate['rate_date'].isin(target_dates)]

if not specific_dates_data.empty:

    output_dir = "problem3_downloads"
    os.makedirs(output_dir, exist_ok=True)

    print(f"-> 총 {len(specific_dates_data)}개의 데이터를 '{output_dir}' 폴더에 한 줄씩 파일로 저장합니다.")
    for index, row in specific_dates_data.iterrows():
        file_name = f"{row['rate_date']}_{row['currency_code']}.csv"
        file_path = os.path.join(output_dir, file_name)
        pd.DataFrame([row]).to_csv(file_path, index=False)
    print("-> 저장 완료\n")
else:
    print("-> 해당 특정 날짜들의 데이터가 존재하지 않습니다.\n")


print("4.DB에 7월 15일의 파운드와 엔화의 환율을 받아오세요.")

july_15_rates = currency_rate[
    (currency_rate['rate_date'] == date(target_year, 7, 15)) & (currency_rate['currency_code'].isin(['GBP', 'JPY']))]
if not july_15_rates.empty:
    file_path = "problem4_july_15.csv"
    july_15_rates.to_csv(file_path, index=False)
    print(f"-> 7월 15일 파운드/엔화 환율 정보를 '{file_path}' 파일로 저장했습니다.\n")
else:
    print("-> 7월 15일의 파운드와 엔화 데이터가 존재하지 않습니다.\n")

print("5.DB에 8월 중 파운드 환율이 0.81 이상에 해당하는 날짜의 정보들을 모두 (다른 통화 환율 포함) 받아 보세요.")

august_gbp_high_mask = (
            (currency_rate['rate_date'].apply(lambda d: d.month == 8)) & (currency_rate['currency_code'] == 'GBP') & (
                currency_rate['rate'] >= 0.81))
dates_with_high_gbp = currency_rate[august_gbp_high_mask]['rate_date'].unique()
result_data = currency_rate[currency_rate['rate_date'].isin(dates_with_high_gbp)]
if not result_data.empty:
    file_path = "problem5_august.csv"
    result_data.to_csv(file_path, index=False)
    print(f"-> 조건을 만족하는 날짜의 모든 데이터 {len(result_data)}줄을 '{file_path}' 파일로 저장했습니다.\n")
else:
    print("-> 8월 중 파운드 환율이 0.81 이상인 날이 존재하지 않습니다.\n")