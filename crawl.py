import os
source = os.environ.get('SOURCE', r"C:\Users\keanu\Documents\smre2")  # 'postgres'  # 'localhost'
import sys
sys.path.append(source)

from sys import platform
import pandas as pd
import numpy as np
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
import datetime as datetime
import time
import os
import psycopg2
import zipfile
import xarray as xr
import netCDF4 as nc
from Tool import db as db
from Tool import util as ut

import sysparam as pa



pd.set_option('display.width', 5000)
pd.set_option('display.max_rows', 5000)
pd.set_option('display.max_columns', 5000)


#DapsIdeal = 49 * (400 +400 + 4 * 11)


# 1 for linux
Head=1
if platform == "linux":
    Head = 1

waitseconds=8
FarmNumber=["16M","6M"]


Core = ['y', 'x', 'target', 'lat', 'lng', 'irradiation', 'large_scale_precipitation',
        'u_component_of_wind', 'v_component_of_wind',
        'temperature', 'specific_humidity', 'relative_humidity', 'visibility', 'dewpoint_temperature',
        'maxgust',
        'low_cloud_cover', 'medium_cloud_cover', 'high_cloud_cover', 'total_cloud_amount',
        'surface_temperature', 'surface_pressure']

Matching = {'time': 'target',
            'latitude': 'lat',
            'longitude': 'lng',
            'NDNSW_surface': 'irradiation',
            'NCPCP_surface': 'large_scale_precipitation',
            'UGRD_10maboveground': 'u_component_of_wind',
            'VGRD_10maboveground': 'v_component_of_wind',
            'TMP_1_5maboveground': 'temperature',
            'SPFH_1_5maboveground': 'specific_humidity',
            'RH_1_5maboveground': 'relative_humidity',
            'VIS_1_5maboveground': 'visibility',
            'DPT_1_5maboveground': 'dewpoint_temperature',
            'MAXGUST_0maboveground': 'maxgust',
            'LCDC_entireatmosphere_consideredasasinglelayer_': 'low_cloud_cover',
            'MCDC_entireatmosphere_consideredasasinglelayer_': 'medium_cloud_cover',
            'HCDC_entireatmosphere_consideredasasinglelayer_': 'high_cloud_cover',
            'TCAR_entireatmosphere_consideredasasinglelayer_': 'total_cloud_amount',
            'TMP_surface': 'surface_temperature',
            'PRES_surface': 'surface_pressure'}






def driversetting(TempPath):

    # Clean Temp Folder
    count = 0
    while 1:

        if count > 10:
            break

        TempFile = os.listdir(TempPath)
        if len(TempFile) == 0:
            break
        else:
            for f in TempFile:
                try:
                    os.remove(os.path.join(TempPath, f))
                    print(f, 'is deleted')

                except Exception as err:
                    print(err)
                    count=count+1
                    time.sleep(waitseconds)


    # Selenium Setting
    options = webdriver.ChromeOptions()
    options.add_experimental_option("prefs", {"download.default_directory": TempPath,
                                              "download.prompt_for_download": False,
                                              "download.directory_upgrade": True,
                                              "safebrowsing_for_trusted_sources_enabled": False,
                                              "safebrowsing.enabled": False})



    if Head == 1:
        options.add_argument('headless') # If you want to hide it, show it.

    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')

    ser = Service(pa.CHROME_DRIVER_PATH)

    #driver = webdriver.Chrome(service=ser, options=options)
    driver = webdriver.Chrome(executable_path=pa.CHROME_DRIVER_PATH, options=options)
    driver.implicitly_wait(waitseconds)

    #driver.set_window_position(0, 0)
    #driver.set_window_size(1000, 3000)

    return driver







def KMOlogin(driver):

    # 홈페이지 실행
    driver.get('https://data.kma.go.kr/cmmn/main.do')
    print('Run website')
    time.sleep(waitseconds)

    #driver.maximize_window()
    time.sleep(waitseconds)
    if Head == 1:
        driver.find_element(By.XPATH, '//*[@id="header"]/button').click()
        driver.find_element(By.XPATH, '//*[@id="gnb"]/ul/li[1]/a').click()
        print('Login without web')

    else:
        # # Enter to login
        driver.find_element(By.XPATH, '//*[@id="loginBtn"]').click()
        print('Login with web')

    time.sleep(waitseconds)

    # Login
    driver.find_element(By.ID,'loginId').send_keys(pa.USER_ID)
    driver.find_element(By.ID,'passwordNo').send_keys(pa.USER_PSD)
    driver.find_element(By.XPATH,'//*[@id="loginbtn"]').click()
    time.sleep(waitseconds)

    return driver






def meteology(selection,Type,Start, End):
    ddaystr = Start.strftime("%Y%m%d")

    URL = pa.URL[Type]
    TEMP = pa.Temp[Type]

    ddaybefore = Start - datetime.timedelta(days=1)
    TargetDay1 = ddaybefore.strftime("%Y%m%d")
    TargetDay2 = End.strftime("%Y%m%d")

    # Selenium Setting
    driver = driversetting(TEMP)

    # KMO Login
    driver = KMOlogin(driver)

    # Obs URL
    driver.get(URL)
    time.sleep(waitseconds)

    # 시작 날짜 & 도착 날짜 청소
    driver.find_element(By.XPATH,'//*[@id="startDt_d"]').clear()
    driver.find_element(By.XPATH,'//*[@id="endDt_d"]').clear()
    print(selection['Do'],selection['Name'],ddaystr,"Date Cleared")
    time.sleep(1)

    # 시작 날짜 & 도착 날짜 선택
    driver.find_element(By.XPATH,'//*[@id="startDt_d"]').send_keys(TargetDay1)
    driver.find_element(By.XPATH,'//*[@id="endDt_d"]').send_keys(TargetDay2)
    print(selection['Do'],selection['Name'],ddaystr,"Date Entered")
    time.sleep(1)

    # 시간 입력
    driver.find_element(By.XPATH,'//*[@id="startHh"]').send_keys('03')
    time.sleep(1)
    driver.find_element(By.XPATH,'//*[@id="endHh"]').send_keys('23')
    print(selection['Do'],selection['Name'],ddaystr,"Hour Entered")
    time.sleep(1)

    # 남도 선택
    driver.find_element(By.XPATH,selection['Area']).click()
    print(selection['Do'],"is selected")
    time.sleep(1)

    driver.find_element(By.XPATH,selection['Local']).click()
    print(selection['Name'], "is select")
    time.sleep(1)

    # 일사 (irradiation)
    # 기온 (temperature)
    # 시정 (visibility)
    # 이슬점 온도 (dewpoint_temperature)
    # 지면 온도 (surface_temperature) ==> kelvin 으로 변환
    # 현지 기압 (surface_pressure hpa -->
    # 습도 relative_humidity large_scale_precipitation

    # Variable Selection
    for v in pa.Variable:
        # 1. 일사: ztree1_35_check
        driver.find_element(By.XPATH,v[2]).click()
        print(v[1], "is selected")
        time.sleep(1)

    # 조회 선택
    driver.find_element(By.XPATH,'//*[@id="dsForm"]/div[3]/button').click()
    print(selection['Do'],selection['Name'],ddaystr,'조회')
    time.sleep(15)

    # csv 선택
    driver.find_element(By.XPATH,'//*[@id="wrap_content"]/div[4]/div[1]/div/a[1]').click()
    print(selection['Do'],selection['Name'],ddaystr,'csv selection')
    time.sleep(15)







    # =================================================
    # Login Ask again
    try:
        driver.find_element(By.XPATH,'//*[@id="_loginId"]').send_keys(pa.USER_ID)
        driver.find_element(By.XPATH,'//*[@id="_passwordNo"]').send_keys(pa.USER_PSD)
        driver.find_element(By.XPATH,'/html/body/div[5]/div/div/div/div/div[2]/div[2]/div/button').click()
        print(selection['Do'],selection['Name'],ddaystr,"New Login Complete.")
        time.sleep(waitseconds)

        # csv 선택
        driver.find_element(By.XPATH,'//*[@id="wrap_content"]/div[4]/div[1]/div/a[1]').click()
        print(selection['Do'],selection['Name'],ddaystr,'csv selection again')
        time.sleep(15)


    except Exception as err:
        print(selection['Do'],selection['Name'],ddaystr,"Additional login is not necessary.")
        time.sleep(1)

    # ==============================================

    # 학술/연구 목적 선택
    try:
        try:
            driver.find_element(By.XPATH,'//*[@id="reqstPurposeCd7"]').send_keys(Keys.SPACE)
            print(selection['Do'],selection['Name'],ddaystr,'Research Selection')
            time.sleep(1)

        except Exception as err:
            print(err)
            driver.find_element(By.XPATH,'/html/body/div[5]/div/div/div/div/div[2]/form/ul/li[16]/input').click()
            print(selection['Do'],selection['Name'],ddaystr,'Research Selection Second Chance')

        try:
            driver.find_element(By.XPATH, '//*[@id="wrap-datapop"]/div/div[2]/div/a[2]').click()
            print(selection['Do'], selection['Name'], ddaystr, '신청')
            time.sleep(waitseconds)

        except Exception as err:
            print(err)
            return 1

    except Exception as err:
        print(selection['Do'], selection['Name'], ddaystr, "Go without selecting the object.")




    # Verify the existence of Zip file
    start = time.time()
    count = 0
    while 1:
        file = os.listdir(TEMP)

        if len(file) == 0:
            count = count + 1
            time.sleep(waitseconds)
            if count == 30:
                driver.close()
                print(selection['Do'],selection['Name'],ddaystr,'File is not downloading')
                return 1

        elif len(file) == 1:
            if file[0][-4:] == 'load':
                time.sleep(waitseconds)

            elif file[0][-4:] == '.csv':
                print(selection['Do'],selection['Name'],ddaystr,'Download Complete')
                ZipName = file[0]
                driver.close()
                break

        end = time.time()
        if (end-start)/60 > 30:
            driver.close()
            print(selection['Do'], selection['Name'], ddaystr, 'File is not downloading')
            return 1


    ZipPath = os.path.join(TEMP, ZipName)
    print(ZipPath,"is downloaded for ",selection['Do'],selection['Name'],ddaystr)









    # --------------------------------- Data Handling ---------------------------------------------------
    # Read CSV
    DownData = pd.read_csv(ZipPath, encoding='cp949')
    print(selection['Do'],selection['Name'],ddaystr,'Original data size is',DownData.shape)


    if DownData.shape[1] != 10:
        print(DownData.shape[1],"The column of original data is different from 10")
        return 1

    del DownData['지점명']
    DownData = DownData.rename(columns={"지점": "aos"})
    DownData = DownData.rename(columns={"일시": "target"})
    DownData["target"] = pd.to_datetime(DownData["target"], format='%Y-%m-%dT%H:%M:%S', utc=False)

    for v in pa.Variable:
        DownData = DownData.rename(columns={v[1]: v[0]})

    DownData = DownData.assign(irradiation=DownData["irradiation"].round(2))





    # ==========================================================================================
    # If that column is missing, please put it as 0.
    Names=['surface_temperature','temperature','large_scale_precipitation',
           'relative_humidity','dewpoint_temperature','irradiation','visibility']
    for n in Names:
        if n not in list(DownData.columns):
            DownData[n]=0

    # ==========================================================================================




    # Standard
    TimeDiff=End-Start
    Gap = TimeDiff.total_seconds() / 3600.0 + 1
    forwardcast = pd.date_range(Start, periods=Gap, freq="1H")
    Container = pd.DataFrame(forwardcast, columns=['target'])

    Cont = pd.merge(Container, DownData, how='left', on=['target'])
    Cont['irradiation'] = Cont['irradiation'].fillna(value=0)
    Cont['large_scale_precipitation'] = Cont['large_scale_precipitation'].fillna(value=0)
    Cont = Cont.fillna(value=-9999)
    Cont = Cont[Cont['aos'] > 0]
    print(selection['Do'], selection['Name'], ddaystr, 'Modified data size is', Cont.shape)


    # Data Morphology
    Cont.loc[0:len(Cont), 'irradiation'] = Cont.loc[0:len(Cont),'irradiation'] * 1000000 / 3600
    Cont.loc[0:len(Cont), 'temperature'] = Cont.loc[0:len(Cont), 'temperature'] + 273.15
    Cont.loc[0:len(Cont), 'surface_temperature'] = Cont.loc[0:len(Cont),'surface_temperature'] + 273.15
    Cont.loc[0:len(Cont), 'relative_humidity']=Cont.loc[0:len(Cont), 'relative_humidity'].astype('int')
    Cont.loc[0:len(Cont), 'visibility'] = Cont.loc[0:len(Cont),'visibility'].astype('int')
    Cont = Cont.round({'irradiation': 2})

    # Remove Zip
    os.remove(ZipPath)
    print(ZipPath, " is deleted for",selection['Do'],selection['Name'],ddaystr)

    return Cont





#
#
#
# def gdps(TargetDay,Hour):
#
#     Type='GDPS'
#
#     URL = pa.URL[Type]
#     TEMP = os.path.join(pa.DataBase, pa.Temp[Type])
#     FinalPath = os.path.join(pa.DataBase, Type)
#
#
#     Dict={}
#     Dict['00'] = 3
#     Dict['06'] = 4
#     Dict['12'] = 5
#     Dict['18'] = 6
#
#     # Selenium Setting
#     driver = driversetting(TEMP)
#
#     # KMO Login
#     driver = KMOlogin(driver)
#     if type(driver).__name__ == 'int':
#         return 1
#
#         # daps
#     driver.get(URL)
#     time.sleep(waitseconds)
#
#     # 경량화
#     driver.find_element(By.XPATH, '//*[@id="wrap_content"]/div[2]/ul/li[2]/a').click()
#     time.sleep(waitseconds)
#
#     # 날짜 및 시간 선택
#     driver.find_element(By.XPATH, '//*[@id="from"]').clear()
#     driver.find_element(By.XPATH, '//*[@id="to"]').clear()
#     time.sleep(1)
#
#     ## 또다른 날짜 및 시간 선택
#     driver.find_element(By.XPATH, '//*[@id="from"]').send_keys(TargetDay)
#     driver.find_element(By.XPATH, '//*[@id="to"]').send_keys(TargetDay)
#     time.sleep(1)
#
#     # Close the date selection
#     driver.find_element(By.XPATH, '//*[@id="ui-datepicker-div"]/div[2]/button').click()
#     time.sleep(1)
#
#     # 전체 요소(target) 선택해제
#     driver.find_element(By.XPATH, '//*[@id="ztree1_1_check"]').click()
#     print(TargetDay, Hour, 'release all hours')
#     time.sleep(1)
#
#     # 원하는 time 선택
#     driver.find_element(By.XPATH, '//*[@id="ztree1_' + str(Dict[Hour]) + '_check"]').click()
#     print(TargetDay, Hour, 'select issue')
#     time.sleep(1)
#
#     # 조회 선택
#     driver.find_element(By.XPATH, '//*[@id="dsForm"]/div[3]/button').click()
#     print(TargetDay, Hour, 'search')
#     time.sleep(waitseconds)
#
#     # 조회된 모든 데이터 선택
#     driver.find_element(By.XPATH, '//*[@id="checkAll"]').click()
#     print(TargetDay, Hour, 'select all data')
#     time.sleep(waitseconds)  # After checkbox
#
#     # 다운로드 선택
#     driver.find_element(By.XPATH, '//*[@id="wrap_content"]/div[4]/div[2]/div[2]/div[2]/a').click()
#     print(TargetDay, Hour, 'download')
#     time.sleep(10)
#
#     # -------------------------------------------------------------------------------------
#     # No data exception handler
#     try:
#         result = driver.switch_to.alert
#         Warning = result.text
#
#         if (int(Warning[8]) == 0) & (Warning[0] == '자'):
#             print(Warning)
#             result.accept()
#             driver.close()
#             return "NoData"
#
#     except Exception as err:
#         print(TargetDay, Hour, "There is data.")
#         time.sleep(5)
#
#     # -------------------------------------------------------------------------------------
#
#     # -------------------------------------------------------------------------------------
#     # driver.window_handles[1]
#     # =================================================
#     # Login Ask again
#     # //*[@id="loginbtn"]
#     # /html/body/div[4]/div/div/div/div/div[2]/div[2]/div/button
#     # Sudden login exception handler
#     try:
#         driver.find_element(By.XPATH, '//*[@id="_loginId"]').send_keys(pa.USER_ID)
#         driver.find_element(By.XPATH, '//*[@id="_passwordNo"]').send_keys(pa.USER_PSD)
#         driver.find_element(By.XPATH, '/html/body/div[4]/div/div/div/div/div[2]/div[2]/div/button').click()
#         print(TargetDay, Hour, "New Login Complete.")
#         time.sleep(waitseconds)
#
#         # csv 선택
#         driver.find_element(By.XPATH, '//*[@id="wrap_content"]/div[4]/div[2]/div[2]/div[2]/a').click()
#         print(TargetDay, Hour, 'download selection again')
#         time.sleep(15)
#
#         try:
#             result = driver.switch_to.alert
#             Warning = result.text
#
#             if (int(Warning[8]) == 0) & (Warning[0] == '자'):
#                 print(Warning)
#                 result.accept()
#                 driver.close()
#                 return "NoData"
#
#         except Exception as err:
#             print(TargetDay, Hour, "There is data.")
#             time.sleep(5)
#
#     except Exception as err:
#         print(TargetDay, Hour, "Additional login is not necessary.")
#         time.sleep(waitseconds)
#
#     # -------------------------------------------------------------------------------------
#
#     # //*[@id="reqstPurposeCd15"]
#     # /html/body/div[4]/div/div/div/div/div[2]/form/ul/li[16]/input
#
#     try:
#         try:
#             driver.find_element(By.XPATH, '//*[@id="reqstPurposeCd7"]').send_keys(Keys.SPACE)
#         except Exception as err:
#             driver.find_element(By.XPATH, '/html/body/div[5]/div/div/div/div/div[2]/form/ul/li[16]/input').click()
#
#         try:
#             driver.find_element(By.XPATH, '//*[@id="sltUsePop"]/div/div/div[2]/div/a[2]').click()  # Works
#         except Exception as err:
#             driver.find_element(By.XPATH, '/html/body/div[4]/div/div/div/div/div[2]/div/a[2]').click()
#
#     except Exception as err:
#         print(TargetDay, Hour, "Go without selecting the object.")
#
#     print(TargetDay, Hour, 'Finish')
#     time.sleep(waitseconds)
#
#     # Verify the existence of Zip file
#     start = time.time()
#     count = 0
#     while 1:
#         file = os.listdir(TEMP)
#
#         if len(file) == 0:
#             count = count + 1
#             time.sleep(waitseconds)
#             if count == 20:
#                 driver.close()
#                 return 1
#
#         elif len(file) == 1:
#
#             if file[0][-4:] == 'load':
#                 time.sleep(waitseconds)
#
#             elif file[0][-4:] == '.zip':
#                 print('Download Complete')
#                 ZipName = file[0]
#                 driver.close()
#                 break
#
#         end = time.time()
#         if (end - start) / 60 > 30:
#             driver.close()
#             print(Type, "Date: ", TargetDay, " Hour: ", Hour, 'File is not downloading')
#             return 1
#
#     ZipPath = os.path.join(TEMP, ZipName)
#
#     # Unzip
#     jungle_zip = zipfile.ZipFile(ZipPath)
#     jungle_zip.extractall(TEMP)
#     jungle_zip.close()
#     print(ZipPath, " is UnZipped")
#
#     # Detect the NC file name
#     FileList = os.listdir(TEMP)
#     for file in FileList:
#         if file[-3:] == '.nc':
#             NcName = file
#             break
#
#     # Remove Zip
#     os.remove(ZipPath)
#     print(ZipPath, " is deleted")
#
#     # Determine where it should go
#     src_path = os.path.join(TEMP, NcName)
#     des_path = os.path.join(FinalPath, NcName)
#
#     # Final SHot
#     Result = DAPSuPLoader(TEMP, NcName)
#
#     try:
#         os.rename(src_path, des_path)
#         Setence = "Upload Complete"
#
#     except Exception as err:
#         print(err)
#         print("Do not move again")
#         Setence = "There is the same file"
#
#     print(Setence)
#
#     return Result
#
#















































# 무조건 하루 단위
# Start: 00H
# End : 23H









def obs(StartTime, EndTime):

    TimeDiff = EndTime - StartTime
    Gap = TimeDiff.total_seconds() / 3600.0 + 1


    Type = 'KOBS'
    Final = pa.Final[Type]
    ddaystr = StartTime.strftime("%Y%m%d")




    ObsVault = []

    # 전라남도 & 전라북도
    for selection in pa.AOS:
        print(selection['Do'], selection['Name'], ddaystr)

        count = 0
        while 1:
            if count > 10:

                # Last Method
                forwardcast = pd.date_range(StartTime, periods=Gap, freq="1H")
                Cont = pd.DataFrame(forwardcast, columns=['target'])
                Cont = Cont.assign(aos=selection['AOS'])

                Names = ['surface_temperature', 'temperature', 'large_scale_precipitation',
                         'relative_humidity', 'dewpoint_temperature', 'irradiation', 'visibility']
                for n in Names:
                    if n not in list(Cont.columns):
                        Cont[n] = 0

                break


            try:
                Cont = meteology(selection,Type,StartTime,EndTime)
                print(Cont)

                if type(Cont).__name__ == 'int':
                    print(selection['Do'],selection['Name'],ddaystr,"Something is wrong2")
                    count = count + 1
                    Exit = 0

                elif (len(Cont['aos'].drop_duplicates()) == 1)  & (Cont.shape[0] == Gap) & (Cont.shape[1] == 9):
                    print(selection['Do'],selection['Name'],ddaystr,"data is good")
                    Exit = 1

                else:
                    count = count + 1
                    Exit = 0

            except Exception as err:
                print(err)
                count = count + 1
                Exit = 0

            if count > 10:
                break


            if Exit == 1:
                # Good
                break

        if type(Cont).__name__ == 'int':
            return 1

        else:
            ObsVault.append(Cont)


    Data = pd.concat(ObsVault, ignore_index=True)

    Data = Data[pa.KOBSColumn]
    Data = Data.sort_values(by=['aos','target'], ascending=[True, True])
    Data = ut.DataMorphology(Data)

    # Check
    if ((len(Data['aos'].drop_duplicates())==11)) & (Data.shape[0] == Gap * 11) & (Data.shape[1] == 9):
        print(selection['Do'],selection['Name'],ddaystr,"Obs data is good")
    else:
        print(selection['Do'],selection['Name'],ddaystr,"Something is wrong3")
        return 1

    # DB
    db.UploadManager(Data, StartTime, EndTime, Type, 'target', Gap*11)


    # Save
    FileLocation = os.path.join(Final, 'OBS' +ddaystr + '.csv')
    Data.to_csv(FileLocation, index=False)


    return Data













def gen(TargetDay,Farm,Method):

    TEMP = pa.Temp['Gen']
    FINAL = pa.Final['Gen']

    ## --------------------------------------------------------------------------------------------
    driver = driversetting(TEMP)

    # 홈페이지 실행
    driver.get(pa.HYOSUNG)
    print('Run WebSite')
    time.sleep(waitseconds)
    ## --------------------------------------------------------------------------------------------


    # Login Sequence
    driver.find_element(By.XPATH,'//*[@id="Txt_1"]').send_keys('jarasolar')
    driver.find_element(By.XPATH, '//*[@id="Txt_2"]').send_keys('abcd1234')
    driver.find_element(By.XPATH, '//*[@id="imageField"]').click()

    #driver.find_element(By.XPATH,'//*[@id="Txt_1"]').send_keys('jarasolar')
    #driver.find_element(By.XPATH,'//*[@id="Txt_2"]').send_keys('abcd1234')
    #driver.find_element(By.XPATH,'//*[@id="imageField"]').click()
    print('login')
    time.sleep(waitseconds)

    # Enter the Statistical Report at Hyosung ESS Monitoring
    driver.find_element(By.XPATH,'//*[@id="form1"]/div[4]/div[1]/div/ul[2]/a[5]/li').click()
    print('Statistical Report')
    time.sleep(waitseconds)

    # 16MW
    driver.find_element(By.XPATH,'//*[@id="SrTop_cbo_plant"]/option['+str(Farm)+']').click()
    print('Select Farm')
    time.sleep(waitseconds)

    # Date Clear
    driver.find_element(By.XPATH,'//*[@id="txt_Calendar"]').clear()
    time.sleep(waitseconds)

    # Date Input
    driver.find_element(By.XPATH,'//*[@id="txt_Calendar"]').send_keys(TargetDay)
    print('Put new date')
    time.sleep(waitseconds)

    # Close the calender
    driver.find_element(By.XPATH,'//*[@id="txt_Calendar"]').send_keys(Keys.ENTER)
    print('Close the calender')
    time.sleep(waitseconds)

    # Search
    driver.find_element(By.XPATH,'//*[@id="submitbtn"]').click()
    print('Search')
    time.sleep(waitseconds)

    # Download
    driver.find_element(By.XPATH,'//*[@id="exldownbtn"]').click()
    #driver.find_element(By.XPATH,'//*[@id="exldownbtn"]').click()
    print('Download')
    time.sleep(waitseconds)


    ## Download
    start = time.time()
    count = 0
    output = "Fail"
    while 1:
        file = os.listdir(TEMP)

        # Wait but there is no file
        if len(file) == 0:
            count = count + 1
            time.sleep(waitseconds)
            if count == 10:
                break

        # Morethan 1 is something wrong
        elif len(file) > 1:
            break

        elif len(file) == 1:

            if file[0][-4:] == '.xls':
                print('Download Complete')
                old_name = file[0]
                new_name = FarmNumber[Farm-1] +'_' + TargetDay  + '.xls'

                src_path = os.path.join(TEMP, old_name)
                des_path = os.path.join(FINAL, new_name)

                if Method == "Upload":
                    genuploader(src_path, Farm)
                    print("Upload is finished! ")

                # File Moving
                FileDayNextDay = datetime.datetime.strptime(TargetDay, "%Y-%m-%d")
                FileDayNextDay = FileDayNextDay + datetime.timedelta(hours=24)
                PreNow = datetime.datetime.today() + datetime.timedelta(hours=pa.AddTime)

                if FileDayNextDay > PreNow:
                    os.remove(src_path)
                    print("Do not save today's file.")
                    break

                else:
                    try:
                        os.rename(src_path, des_path)
                        print("We successfully move the file.")
                        output = "Success"

                    except Exception as err:
                        print(err)
                        print("Do not move again")
                        output = "Fail"

                    time.sleep(waitseconds)
                    break

            else:
                output = "Fail"
                break

        end = time.time()
        if (end - start) / 60 > 30:
            driver.close()
            print('File is not downloading')
            return 1

    return output







def genuploader(FilePath, Farm):

    # Bring DB
    conn = psycopg2.connect(host=pa.host, dbname=pa.dbname, user=pa.user, password=pa.password, port=pa.port)
    cur = conn.cursor()

    # Safe Margin two hours
    Now = datetime.datetime.today() + datetime.timedelta(hours=pa.AddTime) - datetime.timedelta(hours=2)

    # Read
    xls_pv_html = pd.read_html(FilePath)[0]



    # Manipulation
    Result = pd.DataFrame(columns=['target', 'actual'])
    Result = Result.assign(target=xls_pv_html['시간', '시간'])
    Result = Result.assign(actual=xls_pv_html['생산량(kWh)', 'PV 발전량'])
    Result.index = range(0, len(Result))

    RealGen = np.where(Result['target'] != 'Sum')
    Result = Result.loc[RealGen[0], :]

    Result = Result.assign(target=
                           pd.to_datetime(Result["target"],format='%Y-%m-%dT%H:%M:%S', utc=False).dt.tz_localize(None))
    Result = Result.assign(site_id=Farm)







    for i in range(0, len(Result)):
        # print(Result.loc[i:i,:]
        Target = Result.loc[i, 'target']
        SiteID = Result.loc[i, 'site_id']
        Actual = Result.loc[i, 'actual']

        # To make it sure, we only accept past data.
        if Target > Now:
            continue

        select_all_sql = f"select EXISTS(select * from app_collect_generation " \
                         f"where target = TIMESTAMP '%s' AND site_id = %s)" % (Target, SiteID)

        cur.execute(select_all_sql)
        Exists = cur.fetchone()[0]

        if not Exists:
            print("Upload: ",Target, Actual, SiteID)
            query = "INSERT INTO app_collect_generation (target,actual,site_id) values (TIMESTAMP '%s',%s,%s)" % (
            Target, Actual, SiteID)
            cur.execute(query)

        else:
            print("Duplicated ",Target, Actual, SiteID)

    conn.commit()
    cur.close()
    conn.close()

    return Result







def daps(TargetDay,Hour,Type):

    URL = pa.URL[Type]
    TEMP = os.path.join(pa.DataBase, pa.Temp[Type])
    FinalPath = os.path.join(pa.DataBase, Type)

    Dict={}
    if Type == 'LDPS':
        Dict['00'] = 3
        Dict['06'] = 5
        Dict['12'] = 7
        Dict['18'] = 9

    elif Type == 'GDPS':
        Dict['00'] = 3
        Dict['06'] = 4
        Dict['12'] = 5
        Dict['18'] = 6

    # Selenium Setting
    driver = driversetting(TEMP)

    # KMO Login
    driver = KMOlogin(driver)
    if type(driver).__name__ == 'int':
        return 1


    # daps
    driver.get(URL)
    time.sleep(waitseconds)

    # 경량화
    driver.find_element(By.XPATH,'//*[@id="wrap_content"]/div[2]/ul/li[2]/a').click()
    time.sleep(waitseconds)

    # 날짜 및 시간 선택
    driver.find_element(By.XPATH,'//*[@id="from"]').clear()
    driver.find_element(By.XPATH,'//*[@id="to"]').clear()
    time.sleep(1)

    ## 또다른 날짜 및 시간 선택
    driver.find_element(By.XPATH,'//*[@id="from"]').send_keys(TargetDay)
    driver.find_element(By.XPATH,'//*[@id="to"]').send_keys(TargetDay)
    time.sleep(1)

    # Close the date selection
    driver.find_element(By.XPATH,'//*[@id="ui-datepicker-div"]/div[2]/button').click()
    time.sleep(1)

    # 전체 요소(target) 선택해제
    driver.find_element(By.XPATH,'//*[@id="ztree1_1_check"]').click()
    print(TargetDay,Hour,'release all hours')
    time.sleep(1)

    # 원하는 time 선택
    driver.find_element(By.XPATH,'//*[@id="ztree1_' + str(Dict[Hour]) + '_check"]').click()
    print(TargetDay,Hour,'select issue')
    time.sleep(1)

    # 조회 선택
    driver.find_element(By.XPATH,'//*[@id="dsForm"]/div[3]/button').click()
    print(TargetDay,Hour,'search')
    time.sleep(waitseconds)

    # 조회된 모든 데이터 선택
    driver.find_element(By.XPATH,'//*[@id="checkAll"]').click()
    print(TargetDay,Hour,'select all data')
    time.sleep(waitseconds)  # After checkbox

    # 다운로드 선택
    driver.find_element(By.XPATH,'//*[@id="wrap_content"]/div[4]/div[2]/div[2]/div[2]/a').click()
    print(TargetDay,Hour,'download')
    time.sleep(10)


    # -------------------------------------------------------------------------------------
    # No data exception handler
    try:
        result = driver.switch_to.alert
        Warning = result.text

        if (int(Warning[8]) ==0) & (Warning[0]=='자'):
            print(Warning)
            result.accept()
            driver.close()
            return "NoData"

    except Exception as err:
        print(TargetDay,Hour,"There is data.")
        time.sleep(5)

    # -------------------------------------------------------------------------------------




    # -------------------------------------------------------------------------------------
    # driver.window_handles[1]
    # =================================================
    # Login Ask again
    # //*[@id="loginbtn"]
    # /html/body/div[4]/div/div/div/div/div[2]/div[2]/div/button
    # Sudden login exception handler
    try:
        driver.find_element(By.XPATH,'//*[@id="_loginId"]').send_keys(pa.USER_ID)
        driver.find_element(By.XPATH,'//*[@id="_passwordNo"]').send_keys(pa.USER_PSD)
        driver.find_element(By.XPATH, '/html/body/div[4]/div/div/div/div/div[2]/div[2]/div/button').click()
        print(TargetDay,Hour,"New Login Complete.")
        time.sleep(waitseconds)

        # csv 선택
        driver.find_element(By.XPATH,'//*[@id="wrap_content"]/div[4]/div[2]/div[2]/div[2]/a').click()
        print(TargetDay,Hour,'download selection again')
        time.sleep(15)

        try:
            result = driver.switch_to.alert
            Warning = result.text

            if (int(Warning[8]) == 0) & (Warning[0] == '자'):
                print(Warning)
                result.accept()
                driver.close()
                return "NoData"

        except Exception as err:
            print(TargetDay, Hour, "There is data.")
            time.sleep(5)

    except Exception as err:
        print(TargetDay,Hour,"Additional login is not necessary.")
        time.sleep(waitseconds)

    # -------------------------------------------------------------------------------------




 # //*[@id="reqstPurposeCd15"]
 # /html/body/div[4]/div/div/div/div/div[2]/form/ul/li[16]/input

    try:
        try:
            driver.find_element(By.XPATH, '//*[@id="reqstPurposeCd7"]').send_keys(Keys.SPACE)
        except Exception as err:
            driver.find_element(By.XPATH, '/html/body/div[5]/div/div/div/div/div[2]/form/ul/li[16]/input').click()

        try:
            driver.find_element(By.XPATH, '//*[@id="sltUsePop"]/div/div/div[2]/div/a[2]').click()  # Works
        except Exception as err:
            driver.find_element(By.XPATH, '/html/body/div[4]/div/div/div/div/div[2]/div/a[2]').click()

    except Exception as err:
        print(TargetDay,Hour,"Go without selecting the object.")


    print(TargetDay,Hour,'Finish')
    time.sleep(waitseconds)



    # Verify the existence of Zip file
    start = time.time()
    count=0
    while 1:
        file = os.listdir(TEMP)

        if len(file) == 0:
            count=count+1
            time.sleep(waitseconds)
            if count == 20:
                driver.close()
                return 1

        elif len(file) == 1:

            if file[0][-4:] == 'load':
                time.sleep(waitseconds)

            elif file[0][-4:] == '.zip':
                print('Download Complete')
                ZipName = file[0]
                driver.close()
                break

        end = time.time()
        if (end - start) / 60 > 30:
            driver.close()
            print(Type, "Date: ", TargetDay, " Hour: ", Hour,'File is not downloading')
            return 1


    ZipPath = os.path.join(TEMP,ZipName)


    # Unzip
    jungle_zip = zipfile.ZipFile(ZipPath)
    jungle_zip.extractall(TEMP)
    jungle_zip.close()
    print(ZipPath, " is UnZipped")

    # Detect the NC file name
    FileList = os.listdir(TEMP)
    for file in FileList:
        if file[-3:] == '.nc':
            NcName = file
            break

    # Remove Zip
    os.remove(ZipPath)
    print(ZipPath, " is deleted")

    # Determine where it should go
    src_path = os.path.join(TEMP, NcName)
    des_path = os.path.join(FinalPath, NcName)




    # Final SHot
    Result = DAPSuPLoader(TEMP, NcName,Type)

    try:
        os.rename(src_path, des_path)
        Setence = "Upload Complete"

    except Exception as err:
        print(err)
        print("Do not move again")
        Setence = "There is the same file"

    print(Setence)

    return Result



def DAPSuPLoader(NCpath,TargetFileName,Type):

    print(TargetFileName)
    FileName2 = os.path.join(NCpath, TargetFileName)
    ds = xr.open_dataset(FileName2,engine='netcdf4',decode_coords="Coordinates")
    df = ds.to_dataframe()
    df.reset_index(drop=False, inplace=True)
    ds.close()

    # Round locations
    df = df.round({'latitude': 3, 'longitude': 3})


    # Drop
    DropBox= ['SNOL_surface',
              'TMIN_1_5maboveground',
              'TMAX_1_5maboveground',
              'PRMSL_meansealevel']

    for i in DropBox:
        try:
            df = df.drop(columns=i)
        except Exception as err:
            print(err)

    ## Rename
    # df.columns = ['y', 'x', 'target', 'lat', 'lng', 'irradiation', 'large_scale_precipitation',
    #               'u_component_of_wind', 'v_component_of_wind',
    #               'temperature', 'specific_humidity', 'relative_humidity',
    #               'visibility', 'dewpoint_temperature', 'maxgust', 'low_cloud_cover',
    #               'medium_cloud_cover', 'high_cloud_cover', 'total_cloud_amount',
    #               'surface_temperature', 'surface_pressure']


    for k in Matching.keys():
        if k in df.columns:
            df = df.rename(columns={k: Matching[k]})
        else:
            df[Matching[k]]=-9999



    ## -------------------------------------------------------------------------------------------------------------------------

    GoSize = pa.GOSIZE[Type]

    if Type=="LDPS":

        df['y']=df['y']/1500
        df['x']=df['x']/1500

        Data1 = ut.LDapsobs(df)

        df0 = df[(df['y'] >= pa.ZaraSumY - GoSize + 1) & (df['y'] <= pa.ZaraSumY + GoSize) &
                 (df['x'] >= pa.ZaraSumX - GoSize + 1) & (df['x'] <= pa.ZaraSumX + GoSize)]

        Data1.append(df0)

        df1 = df[(df['y'] >= pa.HaeSolarY - GoSize + 1) & (df['y'] <= pa.HaeSolarY + GoSize) &
                 (df['x'] >= pa.HaeSolarX - GoSize + 1) & (df['x'] <= pa.HaeSolarX + GoSize)]

        Data1.append(df1)



    elif Type=="GDPS":

        df['y'] = df['y'] / 12000
        df['x'] = df['x'] / 12000

        Data1 = ut.GDapsobs(df)

        df0 = df[(df['y'] >= pa.ZaraSumGY - GoSize + 1) & (df['y'] <= pa.ZaraSumGY + GoSize) &
                 (df['x'] >= pa.ZaraSumGX - GoSize + 1) & (df['x'] <= pa.ZaraSumGX + GoSize)]

        Data1.append(df0)

        df1 = df[(df['y'] >= pa.HaeSolarGY - GoSize + 1) & (df['y'] <= pa.HaeSolarGY + GoSize) &
                 (df['x'] >= pa.HaeSolarGX - GoSize + 1) & (df['x'] <= pa.HaeSolarGX + GoSize)]

        Data1.append(df1)




    Data = pd.concat(Data1, ignore_index=True)


    ## Issue
    issue = datetime.datetime.strptime(TargetFileName[-13:-3], "%Y%m%d%H")
    Data = Data.assign(issue=issue)

    # Transforming
    Data = Data.assign(target=pd.to_datetime(Data['target']))

    # UTC - KST
    Data['issue'] = Data['issue'] + pd.to_timedelta(9, unit='hour')
    Data['target'] = Data['target'] + pd.to_timedelta(9, unit='hour')

    ## Data Cleaning
    Data = Data[pa.LDPSColumn]  # 1. Re-ordering columns
    Data = Data.sort_values(by=['lng', 'lat', 'issue', 'target'], ascending=[True, True, False, False]) # 4. Sort
    Data = ut.DataMorphology(Data)  # 2. Data Cleaning ==> move to data itself

    # Remove duplicates
    Data = Data.drop_duplicates(subset=['x', 'y', 'issue', 'target'])


    # ## Data Uploading
    issueKST = issue + pd.to_timedelta(9, unit='hour')
    RecentData = Data[Data['target'] < issueKST + datetime.timedelta(hours=72)]

    # Verification
    DapsIdeal = pa.Ideal[Type]
    if len(RecentData) == DapsIdeal:
        print("data length is good. Good to go!")
    else:
        print(len(RecentData), "Data length is very low")

    db.UploadManager(RecentData, issueKST, issueKST, Type, 'issue',DapsIdeal) # 49 * (400+4*11)
    print("DB Uploading is completed")

    return RecentData






def UploadDapsDataFromFiles():
    TempFile = os.listdir(pa.Final['LDPS'])
    k=2277
    for f in TempFile:
        print(k)
        k=k+1
        DAPSuPLoader(pa.Final['LDPS'], f, "All")
    return []





def UploadOBSData():
    # OBS
    Start = pd.Timestamp(year=2021, month=8, day=30, hour=0)
    dti = pd.date_range(Start, periods=210, freq="1D")
    for StartDay in dti:
        EndDay = StartDay + datetime.timedelta(hours=23)
        print(StartDay, EndDay)
        obs(StartDay,EndDay)








def DAPSCheckNenter():
    Type = 'LDPS'
    Content='issue'

    DataRows = 0
    Ideal = pa.Ideal[Type]
    DBNAME = pa.DBNAME[Type]
    DapsIdeal = pa.Ideal[Type]

    stop=0

    dday = pd.Timestamp(year=2022, month=10, day=1, hour=0)
    dti = pd.date_range(dday, periods=60, freq="1D")
    for dd in dti:
        TargetDay = dd.strftime("%Y%m%d")
        for Hour in ['18','12', '06','00']:
            print(TargetDay, " Hour: ", Hour)

            IssueTime = pd.Timestamp(year=dd.year, month=dd.month,day=dd.day, hour=int(Hour))

            count = 1
            while 1:

                clean = 1
                count = count + 1
                try:

                    StartTime = IssueTime + pd.to_timedelta(9, unit='hour')
                    EndTime = StartTime

                    # DB Info DB name, Data File, Data Column
                    conn = psycopg2.connect(host=pa.host, dbname=pa.dbname, user=pa.user, password=pa.password,port=pa.port)



                    # Check with issue time
                    cur = conn.cursor()
                    cur.execute(db.Existing(DBNAME, Content, StartTime, EndTime))
                    Exists = cur.fetchone()[0]

                    if Exists == True:
                        cur = conn.cursor()
                        cur.execute(db.Counting(DBNAME, Content, StartTime, EndTime))
                        NumberOfRows = cur.fetchone()[0]

                        if NumberOfRows == Ideal:  # Perfect case
                            cur = conn.cursor()
                            cur.execute(db.NullTesting(DBNAME, Content, StartTime, EndTime))
                            NullCheck = cur.fetchone()[0]

                            # There is null
                            if NullCheck == True:
                                ORDER = "DELETE"  # There are null values
                                print(ORDER, Ideal, NumberOfRows, DataRows, DapsIdeal,
                                      "There are null data, so please delete old data and insert new one.")

                            else:
                                ORDER = "PASS"
                                print(ORDER, Ideal, NumberOfRows, DataRows, DapsIdeal,
                                      "Ideal Case. The length of new and old data are equal and good.")


                        elif NumberOfRows == DapsIdeal:  # Intention Case, so it is not bad
                            cur = conn.cursor()
                            cur.execute(db.NullTesting(DBNAME, Content, StartTime, EndTime))
                            NullCheck = cur.fetchone()[0]


                            # There is null
                            if NullCheck == True:
                                ORDER = "DELETE"  # There are null values
                                print(ORDER, Ideal, NumberOfRows, DataRows, DapsIdeal,
                                      "There are null data, so please delete old data and insert new one.")

                            else:
                                ORDER = "PASS"
                                print(ORDER, Ideal, NumberOfRows, DataRows, DapsIdeal,
                                      "Perfect Case. The length of new and old data are equal and good.")


                        elif DataRows == Ideal:  # Input is perfect
                            ORDER = "DELETE"
                            print(ORDER, Ideal, NumberOfRows, DataRows, DapsIdeal,
                                  "New data is ideal, so just delete old one and insert new one.")


                        elif (NumberOfRows < DataRows) & (DataRows == DapsIdeal):
                            ORDER = "DELETE"
                            print(ORDER, Ideal, NumberOfRows, DataRows, DapsIdeal, "New one is better.")

                        else:
                            ORDER = "PASS"
                            print(ORDER, Ideal, NumberOfRows, DataRows, DapsIdeal, "This is a rare case. Do nothing")


                    elif Exists == False:
                        ORDER = "DELETE"  # There is no data
                        print(ORDER, Ideal, DataRows, DapsIdeal,
                              "There is no data, so please insert the new data regardless of its length.")

                    else:
                        ORDER = "PASS"  # Please go safely

                    conn.commit()
                    cur.close()
                    conn.close()



                    if ORDER == "DELETE":
                        daps(TargetDay, Hour)


                except Exception as err:
                    clean = 0

                    print(err)
                    if str(err)[0]=='H':
                        stop=1
                        break
                    else:
                        print('----- There is an error, please try again later. ----')

                if (clean == 1) | (count > 5):
                    break

            if stop ==1:
                break

    return []



# 무조건 하루 단위
# Start: 00H <=
# End : 23H >=
def OBSDailyChecker():
    Type = 'KOBS'
    Ideal = pa.Ideal[Type]
    DBNAME = pa.DBNAME[Type]
    Content = 'target'

    dti = pd.date_range(pd.Timestamp(year=2022, month=5, day=16, hour=0), periods=120, freq="1D")

    for StartTime in dti:
        EndTime = StartTime + datetime.timedelta(hours=23)
        print(StartTime, EndTime)

        NRows = 24 * (11)
        DataRows = 24 * (11)

        # DB Info DB name, Data File, Data Column
        conn = psycopg2.connect(host=pa.host, dbname=pa.dbname, user=pa.user, password=pa.password,port=pa.port)

        # Check with issue time
        cur = conn.cursor()
        cur.execute(db.Existing(DBNAME, Content, StartTime, EndTime))
        Exists = cur.fetchone()[0]

        if Exists == True:
            cur = conn.cursor()
            cur.execute(db.Counting(DBNAME, Content, StartTime, EndTime))
            NumberOfRows = cur.fetchone()[0]

            if NumberOfRows == Ideal:  # Perfect case
                cur = conn.cursor()
                cur.execute(db.NullTesting(DBNAME, Content, StartTime, EndTime))
                NullCheck = cur.fetchone()[0]

                # There is null
                if NullCheck == True:
                    ORDER = "DELETE"  # There are null values
                    print(ORDER, Ideal, NumberOfRows, DataRows, NRows,
                          "There are null data, so please delete old data and insert new one.")

                else:
                    ORDER = "PASS"
                    print(ORDER, Ideal, NumberOfRows, DataRows, NRows,
                          "Ideal Case. The length of new and old data are equal and good.")


            elif NumberOfRows == NRows:  # Intention Case, so it is not bad
                cur = conn.cursor()
                cur.execute(db.NullTesting(DBNAME, Content, StartTime, EndTime))
                NullCheck = cur.fetchone()[0]

                # There is null
                if NullCheck == True:
                    ORDER = "DELETE"  # There are null values
                    print(ORDER, Ideal, NumberOfRows, DataRows, NRows,
                          "There are null data, so please delete old data and insert new one.")

                else:
                    ORDER = "PASS"
                    print(ORDER, Ideal, NumberOfRows, DataRows, NRows,
                          "Perfect Case. The length of new and old data are equal and good.")


            elif DataRows == Ideal:  # Input is perfect
                ORDER = "DELETE"
                print(ORDER, Ideal, NumberOfRows, DataRows, NRows,
                      "New data is ideal, so just delete old one and insert new one.")


            elif (NumberOfRows < DataRows) & (DataRows == NRows):
                ORDER = "DELETE"
                print(ORDER, Ideal, NumberOfRows, DataRows, NRows, "New one is better.")

            else:
                ORDER = "PASS"
                print(ORDER, Ideal, NumberOfRows, DataRows, NRows, "This is a rare case. Do nothing")


        elif Exists == False:
            ORDER = "DELETE"  # There is no data
            print(ORDER, Ideal, DataRows, NRows,
                  "There is no data, so please insert the new data regardless of its length.")

        else:
            ORDER = "PASS"  # Please go safely

        conn.commit()
        cur.close()
        conn.close()


        if ORDER == "DELETE":
            obs(StartTime, EndTime)


    return []








# One Time
def OBSDailyUploading():

    T = pd.read_csv("Total.csv")
    Type = 'KOBS'
    Final = pa.Final[Type]

    for v in pa.Variable:
        T = T.rename(columns={v[1]: v[0]})

    del T['지점명']
    T = T.rename(columns={"지점": "aos"})
    T = T.rename(columns={"일시": "target"})
    T["target"] = pd.to_datetime(T["target"], format='%Y-%m-%d %H:%M', utc=False)
    T['irradiation'] = T['irradiation'].fillna(value=0)


    Start = pd.Timestamp(year=2021, month=1, day=1, hour=1)
    forwardcast = pd.date_range(Start, periods=24*587, freq="1H")
    Container = pd.DataFrame(forwardcast, columns=['target'])


    Cont = pd.merge(Container, T, how='left', on=['target'])
    Cont['irradiation'] = Cont['irradiation'].fillna(value=0)
    Cont['large_scale_precipitation'] = Cont['large_scale_precipitation'].fillna(value=0)
    Cont = Cont.fillna(value=-9999)
    Cont = Cont[Cont['aos'] > 0]
    Cont = Cont.assign(vis=Cont["aos"].astype('int'))

    Cont.loc[0:len(Cont), 'irradiation'] = Cont.loc[0:len(Cont), 'irradiation'] * 1000000 / 3600
    Cont.loc[0:len(Cont), 'temperature'] = Cont.loc[0:len(Cont), 'temperature'] + 273.15
    Cont.loc[0:len(Cont), 'surface_temperature'] = Cont.loc[0:len(Cont), 'surface_temperature'] + 273.15
    Cont.loc[0:len(Cont), 'relative_humidity'] = Cont.loc[0:len(Cont), 'relative_humidity'].astype('int')
    Cont.loc[0:len(Cont), 'visibility'] = Cont.loc[0:len(Cont), 'visibility'].astype('int')




    Start = pd.Timestamp(year=2021, month=1, day=2)
    forwardcast = pd.date_range(Start, periods=587, freq="1D")
    for day in forwardcast:
        StartTime = day
        EndTime = day + datetime.timedelta(hours=23)
        ddaystr = StartTime.strftime("%Y%m%d")

        Data = Cont[(Cont['target'] >= StartTime) & (Cont['target'] <= EndTime)]
        print(day, len(Data))

        if len(Data)==11*24:
            Data = Data[pa.KOBSColumn]
            Data = Data.sort_values(by=['aos', 'target'], ascending=[True, True])
            Data = ut.DataMorphology(Data)

            db.UploadManager(Data, StartTime, EndTime, Type, 'target', 24 * 11)

            FileName = 'OBS' +ddaystr + '.csv'
            if not os.path.exists(os.path.join(pa.Final[Type], FileName)):
                # Save
                FileLocation = os.path.join(Final, FileName)
                Data.to_csv(FileLocation, index=False)

        else:
            obs(StartTime, EndTime)


# Additional Gen info updating
def HaeSola():

    # Bring DB
    conn = psycopg2.connect(host=pa.host, dbname=pa.dbname, user=pa.user, password=pa.password, port=pa.port)
    cur = conn.cursor()

    # Read
    Result = pd.read_csv('Gen4.csv')
    Result["target"] = pd.to_datetime(Result["target"], format='%Y-%m-%dT%H:%M:%S', utc=False)

    for i in range(0, len(Result)):
        # print(Result.loc[i:i,:]
        Target = Result.loc[i, 'target']
        SiteID = Result.loc[i, 'site_id']
        Actual = Result.loc[i, 'actual']

        print("Upload: ",Target, Actual, SiteID)
        query = "INSERT INTO app_collect_generation (target,actual,site_id) values (TIMESTAMP '%s',%s,%s)" % (
        Target, Actual, SiteID)
        cur.execute(query)


    conn.commit()
    cur.close()
    conn.close()

    return []




if __name__ == '__main__':

    # OBSDailyChecker()
    #CheckNenter()
    #OBSDailyUploading()
    #UploadOBSData()
    #UploadOBSData()
    #UploadDapsDataFromFiles()


    #CheckNenter()

    #DAPSCheckNenter()


    #OBS
    # Start = pd.Timestamp(year=2021, month=8, day=30, hour=0)
    # dti = pd.date_range(Start, periods=180, freq="1D")
    # for StartDay in dti:
    #     EndDay = StartDay + datetime.timedelta(hours=23)
    #     print(StartDay, EndDay)
    #     obs(StartDay,EndDay)



    # LDPS
    # dday = pd.Timestamp(year=2022, month=7,day=15, hour=0)
    # TargetDay = dday.strftime("%Y%m%d")
    # for Hour in ['18','12', '06','00']:
    #     print(TargetDay, " Hour: ", Hour)
    #     Result = daps(TargetDay, Hour, "Upload")



    ## Real Simulation
    PreNow = datetime.datetime.today() + datetime.timedelta(hours=pa.AddTime)
    Now = pd.Timestamp(year=PreNow.year, month=PreNow.month, day=PreNow.day, hour=0) - datetime.timedelta(days=1)  # 2
    # Now = pd.Timestamp(year=2022, month=8, day=14, hour=0)
    d1 = Now.strftime("%Y-%m-%d")
    dti = pd.date_range(d1, periods=110, freq="-1D")

    Type='GDPS'

    for dd in dti:
        TargetDay = dd.strftime("%Y%m%d")
        for Hour in ['18','12', '06','00']:
            print(TargetDay, " Hour: ", Hour)
            FileName = pa.DAPS_EXT[Type] + TargetDay + Hour + '.nc'

            if not os.path.exists(os.path.join(pa.Final['LDPS'], FileName)):
                print(FileName, 'does not exist')

                Result = daps(TargetDay, Hour,Type)

            else:
                # Although there is a file, we should check whether there is a data or not
                print(FileName, ' exist')

                start = time.time()
                DAPSuPLoader(pa.Final['LDPS'], FileName, Type)
                end = time.time()
                print("It took ", end - start)











    #
    # # Gen
    # StartDay = pd.Timestamp(year=2022, month=7,day=20, hour=0)
    # TargetDay = StartDay.strftime("%Y-%m-%d")
    # Result = gen(TargetDay, 1, "Upload")
    # print(Result)



    # # OBS
    # Start = pd.Timestamp(year=2021, month=5, day=3, hour=0)
    # dti = pd.date_range(Start, periods=90, freq="1D")
    # for StartDay in dti:
    #     EndDay = StartDay + datetime.timedelta(hours=23)
    #     print(StartDay, EndDay)
    #     obs(StartDay,EndDay)














# element = driver.find_element(By.XPATH,a['Local'])

# actions = ActionChains(driver)
# actions.move_to_element(element)
# actions.perform()


    #     print("Observation DB Uploading is completed")
    #
    # except Exception as Err:
    #     print(Err)
    #     return 1



    # horizon = Data['target'] - Data['issue']
    # Data = Data.assign(horizon=horizon.dt.total_seconds() / 3600)
    # Data['horizon'] = Data['horizon'].astype('int')
