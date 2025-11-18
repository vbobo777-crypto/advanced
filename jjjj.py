# HW4_학번.py (Hist/35+36, Fcst/35+36 통합 버전)
import pandas as pd
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.model_selection import TimeSeriesSplit, GridSearchCV
from sklearn.metrics import mean_squared_error
from sklearn.impute import SimpleImputer
import joblib

def rmse(y_true, y_pred):
    return np.sqrt(mean_squared_error(y_true, y_pred))

def to_date_col(df, colname):
    df = df.copy()
    df[colname] = pd.to_datetime(df[colname], errors="coerce").dt.date
    return df

if __name__ == "__main__":
    # === 1) 데이터 로드 ===
    Solar = pd.read_csv("Solar_4.csv")
    WeatherHist_35 = pd.read_csv("WeatherHist_35.csv")
    WeatherHist_36 = pd.read_csv("WeatherHist_36.csv")
    WeatherFcst_35 = pd.read_csv("WeatherFcst_35.csv")
    WeatherFcst_36 = pd.read_csv("WeatherFcst_36.csv")

    # === 2) 날짜/타깃 표준화 ===
    Solar = to_date_col(Solar, "DeliveryDT").rename(columns={"DeliveryDT": "Day", "MW": "SolarPower"})
    WeatherHist_35 = to_date_col(WeatherHist_35, "DeliveryDT").rename(columns={"DeliveryDT": "Day"})
    WeatherHist_36 = to_date_col(WeatherHist_36, "DeliveryDT").rename(columns={"DeliveryDT": "Day"})
    WeatherFcst_35 = to_date_col(WeatherFcst_35, "DeliveryDT").rename(columns={"DeliveryDT": "Day"})
    WeatherFcst_36 = to_date_col(WeatherFcst_36, "DeliveryDT").rename(columns={"DeliveryDT": "Day"})

    # === 3) 불필요한 식별자 제거 ===
    drop_cols_hist = ["WeatherHistId", "WeatherStationId"]
    drop_cols_fcst = ["WeatherFcstId", "WeatherStationId", "FcstDT"]

    WeatherHist_35 = WeatherHist_35.drop(columns=[c for c in drop_cols_hist if c in WeatherHist_35.columns])
    WeatherHist_36 = WeatherHist_36.drop(columns=[c for c in drop_cols_hist if c in WeatherHist_36.columns])
    WeatherFcst_35 = WeatherFcst_35.drop(columns=[c for c in drop_cols_fcst if c in WeatherFcst_35.columns])
    WeatherFcst_36 = WeatherFcst_36.drop(columns=[c for c in drop_cols_fcst if c in WeatherFcst_36.columns])

    # === 4) Hist/Fcst 합치기 ===
    WeatherHist_all = pd.concat([WeatherHist_35, WeatherHist_36], ignore_index=True)
    WeatherFcst_all = pd.concat([WeatherFcst_35, WeatherFcst_36], ignore_index=True)

    # === 5) 학습 데이터 (Hist_all + Solar) ===
    train_df = pd.merge(WeatherHist_all, Solar, on="Day", how="inner").sort_values("Day")
    if train_df.empty:
        raise ValueError("Hist와 Solar 병합 결과가 비었습니다. 날짜 범위를 확인하세요.")

    feature_cols = [c for c in train_df.columns if c not in ["Day", "SolarPower"]]
    X_all = train_df[feature_cols]
    y_all = train_df["SolarPower"]

    # === 6) 시계열 분할 ===
    n = len(train_df)
    split = int(n * 0.8)
    X_train, X_test = X_all.iloc[:split], X_all.iloc[split:]
    y_train, y_test = y_all.iloc[:split], y_all.iloc[split:]

    # === 7) 파이프라인 + GridSearchCV ===
    tscv = TimeSeriesSplit(n_splits=5 if len(X_train) >= 50 else 3)
    pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="mean")),
        ("scaler", StandardScaler()),
        ("ridge", Ridge(random_state=42))
    ])
    param_grid = {"ridge__alpha": np.logspace(-3, 3, 25)}

    gscv = GridSearchCV(
        pipe,
        param_grid,
        scoring="neg_mean_squared_error",
        cv=tscv,
        n_jobs=-1,
        refit=True
    )
    gscv.fit(X_train, y_train)

    # === 8) 성능 출력 ===
    best_alpha = gscv.best_params_["ridge__alpha"]
    cv_rmse = np.sqrt(-gscv.best_score_)
    print(f"[CV] Best alpha = {best_alpha:.6g}, CV RMSE = {cv_rmse:.4f}")

    y_pred = gscv.predict(X_test)
    test_rmse = rmse(y_test, y_pred)
    print(f"[Test] RMSE = {test_rmse:.4f}")

    # === 9) 전체 재학습 후 저장 ===
    final_model = gscv.best_estimator_
    final_model.fit(X_all, y_all)
    joblib.dump(final_model, "MyRidgePipeline.joblib")
    print("[OK] Saved model -> MyRidgePipeline.joblib")

    # === 10) 예보 데이터로 미래 발전량 예측 ===
    fcst_df = WeatherFcst_all.sort_values("Day").copy()
    X_new = fcst_df.reindex(columns=feature_cols)
    y_new = final_model.predict(X_new)

    out = fcst_df[["Day"]].copy()
    out["PredictedSolarPower"] = y_new
    out.to_csv("Forecast_with_Pred.csv", index=False)
    print("[OK] Saved forecast -> Forecast_with_Pred.csv")
