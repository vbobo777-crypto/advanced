import pandas as pd
import numpy as np
import joblib
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_squared_error
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

if __name__ == '__main__':
    # 데이터(Solar, Hist, Fcst) 로드
    Solar = pd.read_csv("Solar_4.csv")
    WeatherHist_35 = pd.read_csv("WeatherHist_35.csv")
    WeatherHist_36 = pd.read_csv("WeatherHist_36.csv")
    WeatherFcst_35 = pd.read_csv("WeatherFcst_35.csv")
    WeatherFcst_36 = pd.read_csv("WeatherFcst_36.csv")

    #데이터의 날짜 컬럼 형식을 통일, 타겟 변수 이름을 'SolarPower'로 표준화
    Solar['Day'] = pd.to_datetime(Solar['DeliveryDT'], errors="coerce").dt.date
    Solar = Solar.rename(columns={"MW": "SolarPower"}).drop(columns="DeliveryDT")

    WeatherHist_35['Day'] = pd.to_datetime(WeatherHist_35['DeliveryDT'], errors="coerce").dt.date
    WeatherHist_36['Day'] = pd.to_datetime(WeatherHist_36['DeliveryDT'], errors="coerce").dt.date
    WeatherFcst_35['Day'] = pd.to_datetime(WeatherFcst_35['DeliveryDT'], errors="coerce").dt.date
    WeatherFcst_36['Day'] = pd.to_datetime(WeatherFcst_36['DeliveryDT'], errors="coerce").dt.date

    # Hist, Fcst 데이터 간에 공통으로 존재하는 컬럼만 추출
    hist_cols = set(WeatherHist_35.columns)
    fcst_cols = set(WeatherFcst_35.columns)
    common_cols = list(hist_cols.intersection(fcst_cols))

    FeatureCols = [col for col in common_cols if col not in ["DeliveryDT", "Day"]]

    # 공통 특성을 기준으로 모든 데이터프레임을 정리
    WeatherHist_35 = WeatherHist_35[['Day'] + FeatureCols]
    WeatherHist_36 = WeatherHist_36[['Day'] + FeatureCols]
    WeatherFcst_35 = WeatherFcst_35[['Day'] + FeatureCols]
    WeatherFcst_36 = WeatherFcst_36[['Day'] + FeatureCols]

    #데이터를 하나로 통합
    WeatherHist_all = pd.concat([WeatherHist_35, WeatherHist_36], ignore_index=True)
    WeatherFcst_all = pd.concat([WeatherFcst_35, WeatherFcst_36], ignore_index=True)

    # WeatherHist_all, Solar 병합하여 데이터셋을 생성
    Total = pd.merge(WeatherHist_all, Solar, on="Day", how="inner").sort_values("Day").drop_duplicates()

    X_all = Total[FeatureCols]
    y_all = Total["SolarPower"]

    # 데이터 분할
    split_point = int(len(Total) * 0.8)
    X_train, X_test = X_all.iloc[:split_point], X_all.iloc[split_point:]
    y_train, y_test = y_all.iloc[:split_point], y_all.iloc[split_point:]

    imputer = SimpleImputer(strategy="mean")
    X_train_imputed = imputer.fit_transform(X_train)
    X_test_imputed = imputer.transform(X_test)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train_imputed)
    X_test_scaled = scaler.transform(X_test_imputed)

    tscv = TimeSeriesSplit(n_splits=5)
    alphas = np.logspace(-3, 3, 25)

    # RidgeCV: TimeSeriesSplit 방식을 사용하여 여러 alpha(람다) 후보 중 최적의 값을 찾는 Ridge 모델
    MyRidgeCV = RidgeCV(alphas=alphas, scoring="neg_mean_squared_error", cv=tscv)
    # .fit(): 위에서 정의한 교차 검증 방식에 따라 최적의 alpha(람다)를 찾는 과정을 자동으로 수행합니다.
    MyRidgeCV.fit(X_train_scaled, y_train)

    # 결과 확인
    best_alpha = MyRidgeCV.alpha_
    y_pred = MyRidgeCV.predict(X_test_scaled)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    print(f"HW4_202214160")
    print(f"[Result] Best alpha = {best_alpha:.4f}, RMSE = {rmse:.4f}")