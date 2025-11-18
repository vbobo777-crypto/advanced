import pandas as pd
import numpy as np
import joblib
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_squared_error
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

if __name__ == '__main__':
    # === 1) 데이터 로드 ===
    Solar = pd.read_csv("Solar_4.csv")
    WeatherHist_35 = pd.read_csv("WeatherHist_35.csv")
    WeatherHist_36 = pd.read_csv("WeatherHist_36.csv")
    WeatherFcst_35 = pd.read_csv("WeatherFcst_35.csv")
    WeatherFcst_36 = pd.read_csv("WeatherFcst_36.csv")

    # === 2) 날짜/타깃 표준화 ===
    Solar['Day'] = pd.to_datetime(Solar['DeliveryDT'], errors="coerce").dt.date
    Solar = Solar.rename(columns={"MW": "SolarPower"}).drop(columns="DeliveryDT")

    WeatherHist_35['Day'] = pd.to_datetime(WeatherHist_35['DeliveryDT'], errors="coerce").dt.date
    WeatherHist_36['Day'] = pd.to_datetime(WeatherHist_36['DeliveryDT'], errors="coerce").dt.date
    WeatherFcst_35['Day'] = pd.to_datetime(WeatherFcst_35['DeliveryDT'], errors="coerce").dt.date
    WeatherFcst_36['Day'] = pd.to_datetime(WeatherFcst_36['DeliveryDT'], errors="coerce").dt.date

    # === 2.5) [수정] 공통 특성 추출 (KeyError 해결) ===
    # Hist와 Fcst 데이터 간의 컬럼 차이를 해결하기 위해 공통으로 존재하는 컬럼만 사용합니다.
    hist_cols = set(WeatherHist_35.columns)
    fcst_cols = set(WeatherFcst_35.columns)
    common_cols = list(hist_cols.intersection(fcst_cols))

    # 사용할 특성(Feature) 목록을 이 공통 컬럼으로 정의합니다. 'Day'는 제외합니다.
    FeatureCols = [col for col in common_cols if col not in ["DeliveryDT", "Day"]]

    # === 3) 불필요한 식별자 제거 ===
    # 이제 공통 컬럼(FeatureCols) 기준으로 데이터를 정리합니다.
    WeatherHist_35 = WeatherHist_35[['Day'] + FeatureCols]
    WeatherHist_36 = WeatherHist_36[['Day'] + FeatureCols]
    WeatherFcst_35 = WeatherFcst_35[['Day'] + FeatureCols]
    WeatherFcst_36 = WeatherFcst_36[['Day'] + FeatureCols]

    # === 4) Hist/Fcst 합치기 ===
    WeatherHist_all = pd.concat([WeatherHist_35, WeatherHist_36], ignore_index=True)
    WeatherFcst_all = pd.concat([WeatherFcst_35, WeatherFcst_36], ignore_index=True)

    # === 5) 학습 데이터 (Hist_all + Solar) ===
    Total = pd.merge(WeatherHist_all, Solar, on="Day", how="inner").sort_values("Day").drop_duplicates()

    X_all = Total[FeatureCols]
    y_all = Total["SolarPower"]

    # === 6) 시계열 분할 ===
    split_point = int(len(Total) * 0.8)
    X_train, X_test = X_all.iloc[:split_point], X_all.iloc[split_point:]
    y_train, y_test = y_all.iloc[:split_point], y_all.iloc[split_point:]

    # === 7) 데이터 수동 전처리 (Imputer, Scaler 수동 적용) ===
    imputer = SimpleImputer(strategy="mean")
    X_train_imputed = imputer.fit_transform(X_train)
    X_test_imputed = imputer.transform(X_test)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train_imputed)
    X_test_scaled = scaler.transform(X_test_imputed)

    # === 8) RidgeCV로 최적 람다 탐색 ===
    tscv = TimeSeriesSplit(n_splits=5)
    alphas = np.logspace(-3, 3, 25)

    MyRidgeCV = RidgeCV(alphas=alphas, scoring="neg_mean_squared_error", cv=tscv)
    MyRidgeCV.fit(X_train_scaled, y_train)

    # === 9) 성능 출력 ===
    best_alpha = MyRidgeCV.alpha_
    y_pred = MyRidgeCV.predict(X_test_scaled)
    test_rmse = np.sqrt(mean_squared_error(y_test, y_pred))

    print(f"[Result] Best alpha = {best_alpha:.4f}, Test RMSE = {test_rmse:.4f}")
