# 샘플 Python 스크립트입니다.
import pandas as pd
import joblib
from sklearn import linear_model
from sklearn.metrics import root_mean_squared_error

if __name__ == '__main__':
    Weather = pd.read_csv('WeatherObservation.csv')
    Solar = pd.read_csv('SolarObservation.csv')
    WeatherForecasting =  pd.read_csv('WeatherForecast.csv')
    Total = pd.merge(Weather,Solar,on='Day',how='inner')

    TotalX=Total.copy()
    del TotalX['SolarPower']
    del TotalX['Day']
    TotalY=Total[['SolarPower']].copy()

    labmda=2
    MyRidge = linear_model.Ridge(alpha=labmda)
    MyRidge.fit(TotalX,TotalY)
    joblib.dump(MyRidge,'MyOwnRidge')

    # Call
    OldRidge=joblib.load('MyOwnRidge')

    RealTotal = pd.merge(WeatherForecasting,Solar,on='Day',how='inner')
    TotalNewX=RealTotal.copy()
    del TotalNewX['SolarPower']
    del TotalNewX['Day']
    Result = OldRidge.predict(TotalNewX)

    performance=root_mean_squared_error(RealTotal['SolarPower'], Result)
    print(performance)


    # reg.coef_
    # array([0.34545455, 0.34545455])
    # reg.intercept_
    # np.float64(0.13636)






