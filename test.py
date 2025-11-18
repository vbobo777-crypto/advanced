import pandas as pd

# CSV 파일 읽기 (앞부분만 불러와도 OK)
Solar_4 = pd.read_csv("Solar_4.csv")
WeatherHist_35 = pd.read_csv("WeatherHist_35.csv")
WeatherHist_36 = pd.read_csv("WeatherHist_36.csv")
WeatherFcst_35 = pd.read_csv("WeatherFcst_35.csv")
WeatherFcst_36 = pd.read_csv("WeatherFcst_36.csv")

# 각 파일의 컬럼명 출력
print("Solar_4 columns:", Solar_4.columns.tolist())
print("WeatherHist_35 columns:", WeatherHist_35.columns.tolist())
print("WeatherHist_36 columns:", WeatherHist_36.columns.tolist())
print("WeatherFcst_35 columns:", WeatherFcst_35.columns.tolist())
print("WeatherFcst_36 columns:", WeatherFcst_36.columns.tolist())