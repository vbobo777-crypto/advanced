import requests
import pandas as pd
import datetime

def get_asos_data(start_dt, start_hh, end_dt, end_hh, stn_ids):

    SERVICE_KEY = "c928fd4bb2adf0ec48700d17f689cc08981e64f624fe244b8d93df717e08840e"

    API_ENDPOINT = "http://apis.data.go.kr/1360000/AsosHourlyInfoService/getWthrDataList"

    params = {
        "serviceKey": SERVICE_KEY,
        "pageNo": "1",
        "numOfRows": "100",
        "dataType": "JSON",
        "dataCd": "ASOS",
        "dateCd": "HR",  # 시간 단위
        "startDt": start_dt,  # 시작일 (YYYYMMDD)
        "startHh": start_hh,  # 시작시 (HH)
        "endDt": end_dt,  # 종료일 (YYYYMMDD)
        "endHh": end_hh,  # 종료시 (HH)
        "stnIds": stn_ids  # 종관 번호
    }

    try:
        response = requests.get(API_ENDPOINT, params=params, timeout=10)

        response.raise_for_status()

        data = response.json()

        if data.get('response', {}).get('header', {}).get('resultCode') == '00':
            items = data.get('response', {}).get('body', {}).get('items', {}).get('item', [])

            if not items:
                print(f"[{start_dt} {start_hh}시 ~ {end_dt} {end_hh}시] 데이터를 찾을 수 없습니다. (정상 응답이나 데이터 없음)")
                return pd.DataFrame()

            df = pd.DataFrame(items)
            return df
        else:
            print(f"API 오류: {data.get('response', {}).get('header', {}).get('resultMsg')}")
            return pd.DataFrame()

    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP 요청 오류: {http_err}")
        print("API 키가 아직 활성화되지 않았거나, 잘못된 키입니다.")
        return pd.DataFrame()
    except Exception as e:
        print(f"데이터 처리 중 오류 발생: {e}")
        return pd.DataFrame()

if __name__ == "__main__":

    # 종관 번호 -> 서울 '108'
    STATION_ID = '108'

    # 기간1 = 2024년 12월 04일 15시~18시
    period1 = {"start_dt": "20241204", "start_hh": "15", "end_dt": "20241204", "end_hh": "18"}

    # 기간2 = 2025년 06월 04일 12시~16시
    period2 = {"start_dt": "20250604", "start_hh": "12", "end_dt": "20250604", "end_hh": "16"}

    # 기간3 = 제출일(2025년 11월 18일) 이틀전(2025년 11월 16일)의 00시~03시의 데이터를
    today = datetime.date.today()
    submission_date_minus_2 = today - datetime.timedelta(days=2)
    target_date_str = submission_date_minus_2.strftime("%Y%m%d")

    period3 = {"start_dt": target_date_str, "start_hh": "00", "end_dt": target_date_str, "end_hh": "03"}

    df1 = get_asos_data(**period1, stn_ids=STATION_ID)
    df2 = get_asos_data(**period2, stn_ids=STATION_ID)
    df3 = get_asos_data(**period3, stn_ids=STATION_ID)
    all_data = pd.concat([df1, df2, df3], ignore_index=True)

    if not all_data.empty:
        all_data.to_csv("asos_weather_data.csv", index=False, encoding='utf-8-sig')
        print(all_data.to_string())
