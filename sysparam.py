import pandas as pd
import os
source = os.environ.get('SOURCE', r"C:\Users\keanu\Documents\smre2")  # 'postgres'  # 'localhost'
# #source = os.environ.get('SOURCE', r"/home/keanu/smre2/")
import sys
sys.path.append(source)

import time
from sys import platform

### For Linux
# conda install -c conda-forge cfgrib



## Enviroment Variables
Docker = os.environ.get('Docker', 'No')
RunPlatform = os.environ.get('Platform', 'School')

dbname = "phaethon"
user = "phaethon"
password = os.environ.get('DB_PASSWORD', 'Tesla!488')  # 'postgres'  # 'localhost'
host = os.environ.get('DB_HOST', 'localhost')  # 'postgres'  #  '203.252.148.141'
port = os.environ.get('DB_PORT', 1168)
DockerBase = 'F:\SMRE'
DataBase = os.path.join(DockerBase, 'data')
ModelBase = os.path.join(DockerBase, 'model')
Computer = []
Source = os.environ.get('SOURCE', r"C:\Users\keanu\Documents\smre2")




if platform == "win32":
    print("This is a window computer and local")

    Computer = os.environ['COMPUTERNAME']

    Source = os.environ.get('SOURCE', r"C:\Users\keanu\Documents\smre2")

    # American LapTop
    if Computer == 'LAPTOP-CR3E05J2':
        print("This is a laptop or laptop docker")

        ## ------------------------ Important! [1] Please choose this -------------------------------------
        DockerBase = 'D:\SMRE'
        DataBase = os.path.join(DockerBase, 'data')
        ModelBase = os.path.join(DockerBase, 'model')

        CHROME_DRIVER_PATH = os.path.join(DockerBase, 'chrome', 'chromedriver.exe')
        ## Local
        host = os.environ.get('DB_HOST', '203.252.148.141')  # 'postgres'  # 'localhost' 203.252.148.141
        port = os.environ.get('DB_PORT', 1168)
        POSTGRE = 'DB'
        # host = os.environ.get('DB_HOST', 'localhost')  # 'postgres'  # 'localhost'
        # port = os.environ.get('DB_PORT', 3333)
        ## -------------------------------------------- Important! [1] Please choose this -----------------------


    # School
    elif Computer == "DESKTOP-VNS6CPE":
        print("This is a school computer or docker")
        ## ----------------------------------------------------- Important! [1] Please choose this --------------
        DockerBase = 'J:\SMRE' # TODO
        DataBase = os.path.join(DockerBase, 'data')
        ModelBase = os.path.join(DockerBase, 'model')

        CHROME_DRIVER_PATH = os.path.join(DockerBase, 'chrome', 'chromedriver.exe')

        ## DB
        host = os.environ.get('DB_HOST', '203.252.148.141')  # 'postgres'  # 'localhost' 203.252.148.141
        port = os.environ.get('DB_PORT', 1168)
        POSTGRE = 'DB'
        ## ----------------------------------------------------- Important! [1] Please choose this --------------



    # Home
    elif Computer == 'DESKTOP-ILEP7LL':
        print("This is a home computer or docker")

        DockerBase = 'I:\SMRE'
        DataBase = os.path.join(DockerBase, 'data')
        ModelBase = os.path.join(DockerBase, 'model')

        CHROME_DRIVER_PATH = os.path.join(DockerBase, 'chrome', 'chromedriver.exe')
        ## Server
        host = os.environ.get('DB_HOST', '203.252.148.141')  # 'postgres'  # 'localhost'
        port = os.environ.get('DB_PORT', 1168)
        POSTGRE = 'DB'

        # host = os.environ.get('DB_HOST', 'localhost')  # 'postgres'  # 'localhost'
        # port = os.environ.get('DB_PORT', 3333)



elif platform == 'darwin':
    print('This is the Mac')

    Computer = os.environ['HOME']

    DockerBase = '/Users/keanu/SMRE'
    Base = os.path.join(DockerBase, 'data')
    ModelBase = os.path.join(DockerBase, 'Model')

    ## DB
    host = os.environ.get('DB_HOST', '203.252.148.141')  # 'postgres'  # 'localhost'
    port = os.environ.get('DB_PORT', 1168)
    POSTGRE = 'DB'


elif platform == "linux":

    CHROME_DRIVER_PATH = '/usr/local/bin/chromedriver'

    Source = os.environ.get('SOURCE', '/home/smre2')

    Computer = os.environ['HOME']

    # This is a linux1
    if os.environ['HOME'] == '/home/keanu':
        print('This is the second linux server')

        DockerBase = '/home/keanu'
        DataBase = os.path.join(DockerBase, 'data')
        ModelBase = os.path.join(DockerBase, 'Model')

        ## DB
        host = os.environ.get('DB_HOST', '203.252.148.141')  # 'postgres'  # 'localhost'
        port = os.environ.get('DB_PORT', 1168)
        POSTGRE = 'DB'

    # This is a linux0
    elif os.environ['HOME'] == '/home/smre':
        print('linux')

        DockerBase = '/home/smre/PHAETHON'
        DataBase = os.path.join(DockerBase, 'data')
        ModelBase = os.path.join(DockerBase, 'model')

        ## DB
        host = os.environ.get('DB_HOST', '203.252.148.141')  # 'postgres'  # 'localhost' phaethon
        port = os.environ.get('DB_PORT', 1168)
        POSTGRE = 'data'

    # This is a docker
    elif os.environ['HOME'] == '/root':
        print('docker')
        DockerBase = os.environ.get('DockerLoc', '/home/smre/PHAETHON')
        DataBase = os.path.join(DockerBase, 'data')
        ModelBase = os.path.join(DockerBase, 'model')

        ## DB
        host = os.environ.get('DB_HOST', 'localhost')  # 'smre_db_1'  # 'localhost' 203.252.148.141
        port = os.environ.get('DB_PORT', 1168)  # 5432
        POSTGRE = 'data'











# --------------    Case Specific      --------------------------------------------------------------------------------

Capacity = 99986
LATITUDE = {"Jara": 34.69,"HaeSol":35.097}
LONGITUDE = {"Jara": 126.19,"HaeSol":126.112}


# Jarasum: 34.69 126.19
# Hasola:


# -------------------------------------------------------------------------------------------------------------------



# American Time
if time.tzname[1] == '중부 일광 절약 시간':
    AddTime = 15
else:
    AddTime = 0

# Im in korea
AddTime = 0

TopNumber = 2

# 기상청 아이디 비번
USER_ID = 'hello.keanu@kakao.com'
USER_PSD = 'energysystem1!'

Temp = {"LDPS": os.path.join(DataBase, 'LDPSTemp'),
        "GDPS": os.path.join(DataBase, 'GDPSTemp'),
        "KOBS": os.path.join(DataBase, 'OBSTemp'),
        "Gen": os.path.join(DataBase, 'GenTemp'),
        "EMRT": os.path.join(DataBase, 'ECMWFTemp'),
        "Solcast": os.path.join(DataBase, 'SolcastTemp')}


FTPtemp = {"LDPS": os.path.join(DataBase, 'FTP', 'LDPS', 'Temp')}


Final = {"LDPS": os.path.join(DataBase, 'LDPS'),
         "GDPS": os.path.join(DataBase, 'GDPS'),
         "KOBS": os.path.join(DataBase, 'OBS'),
         "Gen": os.path.join(DataBase, 'Generation'),
         "EMRT": os.path.join(DataBase, 'ECMWF'),
         "Solcast": os.path.join(DataBase, 'Solcast')}

UploadFile={"LDPS": os.path.join(Source, 'LDPSupload.csv'),
            "GDPS": os.path.join(Source, 'GDPSupload.csv'),
            "LFTP": os.path.join(Source, 'LFTPupload.csv'),
            "KOBS": os.path.join(Source, 'OBSupload.csv'),
            "Gen": os.path.join(Source, 'Genupload.csv'),
            "WOBS": os.path.join(Source, 'weatherhistoryupload.csv'),
            "WFOR": os.path.join(Source, 'weatherforecastupload.csv'),
            "EMRT": os.path.join(Source, 'ECMrealtimeupload.csv'),
            "SFOR": os.path.join(Source, 'SolcastForecastupload.csv')}


DBNAME = {"KOBS": 'app_collect_aos',
          "LDPS": 'app_collect_ldps',
          "GDPS": 'app_collect_gdps',
          "WFOR": 'app_collect_weatherbitforecast',
          'WOBS': 'app_collect_weatherbithistory',
          'EMRT': 'app_collect_ecmrt',
          'SFOR': 'app_collect_solcastfor',
          'SOBS': 'app_collect_solcasthis'
          }



# Basic1 = {'LDPS': ['lat', 'lng', 'issue', 'target'],
#           'API': ['lat', 'lng', 'issue', 'target'],
#           'KOBS': ['AOS','target'],
#           'HIS': ['lat', 'lng', 'target']}



Color = {"KOBS": 'measure',
         'WOBS': 'measure',
         'SOBS': 'measure',
         'SFOR': 'forecast',
         "LDPS": 'forecast',
         "GDPS": 'forecast',
         "WFOR": 'forecast',
         'EMRT': 'forecast'}

Basic = {"KOBS": ['aos','target'],
         "LDPS": ['lat', 'lng', 'issue', 'target'],
         "GDPS": ['lat', 'lng', 'issue', 'target'],
         "WFOR": ['lat', 'lng', 'issue', 'target'],
         'WOBS': ['lat', 'lng', 'target'],
         "SFOR": ['lat', 'lng', 'issue', 'target'],
         'SOBS': ['lat', 'lng', 'target'],
         'EMRT': ['lat', 'lng', 'issue', 'target']}


Basic1 = {'forecast': ['lat', 'lng', 'issue', 'target'],'measure': ['lat', 'lng', 'target']}
Basic0 = {'forecast': ['target','horizon'],'measure': ['target']}
Content = {'forecast': 'issue','measure': 'target'}

Ideal = {"KOBS": 24 * 11,
         "LDPS": 49 * (400 + 400 + 4*11),
         "GDPS": 8 * 3 * 164,
         "WFOR": 48 * (400 + 400 + 436 + 11),
         'WOBS': 24 * (400 + 400 + 436 + 11),
         'EMRT': 48 * (436),
         'SFOR': 49 * (1),
         }


DAPS_EXT = {"LDPS": 'l015_v070_erlo_unis_20kind.',
            "GDPS": 'g120_v070_erea_unis_20kind.'}



Matching = {'ndns': 'irradiation',
            'ncpc': 'large_scale_precipitation',
            'ugrd': 'u_component_of_wind',
            'vgrd': 'v_component_of_wind',
            'tmpr': 'temperature',
            'spfh': 'specific_humidity',
            'rhwt': 'relative_humidity',
            'visi': 'visibility',
            'dptp': 'dewpoint_temperature',
            'maxg': 'maxgust',
            'lcdc': 'low_cloud_cover',
            'mcdc': 'medium_cloud_cover',
            'hcdc': 'high_cloud_cover',
            'tcar': 'total_cloud_amount',
            'tmps': 'surface_temperature',
            'pres': 'surface_pressure'}



GOSIZE = {"LDPS": 10, "GDPS": 5}

ZaraSumX = 269
ZaraSumY = 171

HaeSolarX = 265
HaeSolarY = 200

ZaraSumGX = 246
ZaraSumGY = 179

HaeSolarGX = 246
HaeSolarGY = 183



URL={'KOBS' : 'https://data.kma.go.kr/data/grnd/selectAsosRltmList.do?pgmNo=36',
     'LDPS':'https://data.kma.go.kr/data/rmt/rmtLightList.do?code=340&pgmNo=65&tabNo=5',
     "GDPS": 'https://data.kma.go.kr/data/rmt/rmtLightList.do?code=312&pgmNo=64&tabNo=5'}

HYOSUNG = 'http://hess.hyosung.com/HsMain/HM020.aspx'

Var = {'measure': 'target','forecast': 'issue'}

WBHistoryColumn = ['lng', 'lat', 'target', 'wind_spd', 'wind_dir', 'temp', 'app_temp',
                   'precip', 'slp', 'pres','dewpt', 'rh',
                   'clouds', 'uv', 'dhi', 'dni', 'ghi', 'solar_rad', 'vis']

WBForecastColumn = ['lng', 'lat', 'target', 'issue', 'wind_gust_spd', 'wind_spd', 'wind_dir', 'temp',
                    'app_temp', 'pop', 'precip',
                    'slp', 'pres', 'dewpt', 'rh', 'clouds_low', 'clouds_mid', 'clouds_hi', 'clouds',
                    'uv', 'dhi', 'dni', 'ghi', 'solar_rad', 'vis', 'ozone']

LDPSColumn = ['y', 'x', 'lng', 'lat', 'target', 'issue',
              'irradiation', 'large_scale_precipitation',
              'u_component_of_wind', 'v_component_of_wind',
              'temperature', 'specific_humidity', 'relative_humidity', 'visibility','dewpoint_temperature','maxgust',
              'low_cloud_cover', 'medium_cloud_cover', 'high_cloud_cover', 'total_cloud_amount',
              'surface_temperature', 'surface_pressure']

ECMWFRT=['lat','lng','issue','target','ssrd','ssr','dsrp','uvb','tsr','par','tisr']


SOLCAST=['lat','lng','issue','target',
         'air_temp','dni','ghi','dhi','gti','azimuth','dewpoint_temp','albedo',
         'wind_direction_10m','wind_direction_100m','wind_speed_100m','wind_speed_10m',
         'precipitation_rate','snow_water','snow_soiling_ground','snow_soiling_rooftop',
         'precipitable_water','relative_humidity','surface_pressure','zenith','cloud_opacity'
         ]

KOBSColumn = ['target','aos','temperature','large_scale_precipitation','relative_humidity',
              'dewpoint_temperature','irradiation','visibility','surface_temperature']

Columns={'KOBS':tuple(KOBSColumn),
         'LDPS':tuple(LDPSColumn),
         'GDPS':tuple(LDPSColumn),
         'WOBS':tuple(WBHistoryColumn),
         'WFOR':tuple(WBForecastColumn),
         'EMRT':tuple(ECMWFRT),
         'SFOR':tuple(SOLCAST)}


UseFull = ['ndns',
           'ncpc',
           'ugrd',
           'vgrd',
           'tmpr',
           'spfh',
           'rhwt',
           'visi',
           'dptp',
           'maxg',
           'lcdc',
           'mcdc',
           'hcdc',
           'tcar',
           'tmps',
           'pres']

UseLess = {'LDPS': ['snol', 'lspr', 'lssr', 'hpba', 'hfso', 'llri', 'hfsf',
                    'xblw', 'yblw', 'lhtf', 'tmin', 'tmax', 'tomf',
                    '15tl', '15qt',
                    'shf1', 'shf2', 'shf3', 'shf4', 'shf5', 'shf6', 'shf7', 'shf8', 'shf9',
                    'htbm', 'scst', 'dscn', 'dsco',
                    'smc1', 'smc2', 'smc3', 'smc4', 'hdlb',
                    'sto1', 'sto2', 'sto3', 'sto4', 'sto5', 'sto6', 'sto7', 'sto8', 'sto9',
                    'wcn1', 'wcn2', 'wcn3', 'wcn4', 'wcn5',
                    '15t1', '15t2', '15t3', '15t4', '15t5', '15t6', '15t7', '15t8', '15t9',
                    '15h1', '15h2', '15h3', '15h4', '15h5', '15h6', '15h7', '15h8', '15h9',
                    'stc1', 'stc2', 'stc3', 'stc4', 'stc5',
                    'hdlb', 'cblt', 'snom',
                    'smc1', 'smc2', 'smc3', 'smc4', 'tso1', 'tso2', 'tso3', 'tso4',
                    'cblt', 'wbfl', 'cb25', 'cb45', 'cfb1', 'prms',
                    'rofr', 'srof', 'fice', 'snoa', 'hpbl', 'sfcr', 'fice', 'dist'],
           'GDPS': ['snol', 'lssr', 'hstd', 'xgws', 'ygws', 'hfic', 'hfso', 'llri',
                    'hfsf', 'xblw', 'yblw', 'tmof', 'wmef', 'essa', 'subs', 'evos', 'smlh', 'tmin', 'tmax',
                    'tomf', 'fogf', '15tl', '15qt', 'shfl', 'stab', 'wmxb',
                    'acpc', 'snoc', 'cpra', 'csra', 'pccb', 'pcct', 'ihcb', 'ihct', 'cape',
                    'lcca', 'plcb', 'plct', 'ilcb', 'ilct',
                    'ucap', 'upci', 'cdco', 'snom',
                    'rofl', 'srof', 'soil', 'cwc',
                    'smc1', 'smc2', 'smc3', 'smc4',
                    'tso1', 'tso2', 'tso3', 'tso4', 'cb25', 'cb45',
                    'wbfl', 'tcth', 'prms', 'snoa',
                    'hpbl', 'sfcr', 'land', 'fice', 'dist']
           }



RunSet=[['EMRT', 'EMRT','total','RF'],
        ['EMRT', 'EMRT','total','GBM'],
        ['EMRT', 'EMRT','hour','RF'],
        ['EMRT', 'EMRT','hour','GBM'],
        ['LDPS', 'LDPS','total','RF'],
        ['LDPS', 'LDPS','total','GBM'],
        ['LDPS', 'LDPS','hour','RF'],
        ['LDPS', 'LDPS','hour','GBM'],
        ['KOBS', 'LDPS','total','RF'],
        ['KOBS', 'LDPS','total','GBM'],
        ['KOBS', 'EMRT', 'total', 'RF'],
        ['KOBS', 'EMRT', 'total', 'GBM']]



#RunSet=[['LDPS', 'LDPS','total','RF']]








AOS=[]


# 1. 강진군 A=[259, 34.644, 126.784
A={}
A['aos']=259
A['lat']=34.644
A['lng']=126.784
A['Name']='강진군'
A['Do']='전라남도'
A['Area']='//*[@id="ztree_74_switch"]'
A['Local']='//*[@id="ztree_75_check"]'
AOS.append(A)

# 2. 광양시 A=[266, 34.943	127.691
A={}
A['aos']=266
A['lat']=34.943
A['lng']=127.691
A['Name']='광양시'
A['Do']='전라남도'
A['Area']='//*[@id="ztree_74_switch"]'
A['Local']='//*[@id="ztree_77_check"]'
AOS.append(A)

# 전남
# 3. 목포
A={}
A['aos']=165
A['lat']=34.817
A['lng']=126.381
A['Name']='목포'
A['Do']='전라남도'
A['Area']='//*[@id="ztree_74_switch"]'
A['Local']='//*[@id="ztree_78_check"]'
AOS.append(A)

# 4. 보성군 A=[258, 34.763, 127.212
A={}
A['aos']=258
A['lat']=34.763
A['lng']=127.212
A['Name']='보성군'
A['Do']='전라남도'
A['Area']='//*[@id="ztree_74_switch"]'
A['Local']='//*[@id="ztree_80_check"]'
AOS.append(A)

# 5. 여수 A=[168, 34.739, 127.741
A={}
A['aos']=168
A['lat']=34.739
A['lng']=127.741
A['Name']='여수'
A['Do']='전라남도'
A['Area']='//*[@id="ztree_74_switch"]'
A['Local']='//*[@id="ztree_82_check"]'
AOS.append(A)

# 6. 영광군 A=[252, 35.283, 126.477
A={}
A['aos']=252
A['lat']=35.283
A['lng']=126.477
A['Name']='영광군'
A['Do']='전라남도'
A['Area']='//*[@id="ztree_74_switch"]'
A['Local']='//*[@id="ztree_83_check"]'
AOS.append(A)

# 7. 흑산도 A=[169, 34.687, 125.451
A={}
A['aos']=169
A['lat']=34.687
A['lng']=125.451
A['Name']='흑산도'
A['Do']='전라남도'
A['Area']='//*[@id="ztree_74_switch"]'
A['Local']='//*[@id="ztree_90_check"]'
AOS.append(A)


# 전북
# 8. 전주  A=[146,
A={}
A['aos']=146
A['lat']=35.841
A['lng']=127.117
A['Name']='전주'
A['Do']='전라북도'
A['Area']='//*[@id="ztree_91_switch"]'
A['Local']='//*[@id="ztree_100_check"]'
AOS.append(A)

# 9. 고창 A=[172,
A={}
A['aos']=172
A['lat']=35.348
A['lng']=126.598
A['Name']='고창'
A['Do']='전라북도'
A['Area']='//*[@id="ztree_91_switch"]'
A['Local']='//*[@id="ztree_92_check"]'
AOS.append(A)

# 10. 고창군 A=[251,
A={}
A['aos']=251
A['lat']=35.426
A['lng']=126.696
A['Name']='고창군'
A['Do']='전라북도'
A['Area']='//*[@id="ztree_91_switch"]'
A['Local']='//*[@id="ztree_93_check"]'
AOS.append(A)

# 11. 순창군
A={}
A['aos']=254
A['lat']=35.371
A['lng']=127.128
A['Name']='순창군'
A['Do']='전라북도'
A['Area']='//*[@id="ztree_91_switch"]'
A['Local']='//*[@id="ztree_97_check"]'
AOS.append(A)




# ------------------------------------------------------------------------------------------------
# 1. 지면 온도 (surface_temperature) ==> kelvin 으로 변환
# 2. 기온 (temperature)
# 3. 강수량 large_scale_precipitation
# 4. 습도 relative_humidity
# 5. 이슬점 온도 (dewpoint_temperature)
# 6. 일사 (irradiation)
# 7. 시정 (visibility)

Variable=[]
Variable.append(['surface_temperature', '지면온도(°C)' ,'//*[@id="ztree1_3_check"]'])
Variable.append(['temperature','기온(°C)','//*[@id="ztree1_12_check"]'])
Variable.append(['large_scale_precipitation','강수량(mm)','//*[@id="ztree1_15_check"]'])
Variable.append(['relative_humidity','습도(%)','//*[@id="ztree1_23_check"]'])
Variable.append(['dewpoint_temperature', '이슬점온도(°C)','//*[@id="ztree1_26_check"]'])
Variable.append(['irradiation', '일사(MJ/m2)','//*[@id="ztree1_35_check"]'])
Variable.append(['visibility','시정(10m)','//*[@id="ztree1_46_check"]'])
# ------------------------------------------------------------------------------------------------






FarmSet=5
Jumper=5
DataReceivingType = 1  # 2 for initial running, 1 for the validation
PreviousDays = 30
RepresentativeHorizon=0
# Mostly Setting for Docker.

Param = {}
Param["Jumper"] = Jumper
Param["FarmSet"] = FarmSet
Param["Mode"] = "training"
Param["SubMode"] = "training"
Param["Head"] = "training"
Param["Case"] = "MPP1"


Param['sep'] = 'total'  # hour, total, horhour, horizon
Param['machine'] = "RF"
Param["CVP"] = 0.1
Param["ErrorThresh"] = 100                           # Docker


# RF
Param['RF_Depth'] = 30
Param["RF_njob"] = -1
Param['RF_Tree'] = 5000
Param['RF_MinLeaf'] = 2
Param['RFMF'] = 1
Param['max_samples'] = 0.5 #0.5

## GBM
Param['GBM_Tree'] = 1000  # 500 ~ 1000
Param['GBM_LR'] = 0.03
Param['GBM_Depth'] = 3  # 3 ~ 10 7
Param['GBMMF'] = 1.0
Param['subsample'] = 0.5


# SVM
#Param["C"] = 10000000
#Param["Gamma"] = 0.0001
#Param["Epsilon"] = 0.00001

CSV = os.path.join(DataBase, 'CSV')
Submission = os.path.join(DataBase, 'Submission')

## Printing
print("Docker: ", Docker)
print("Computer: ", Computer)
print("Host: ", host)
print("Port: ", port)
print("Source: ", Source)
print("Download Location: ", DataBase)
print("Model Location: ", ModelBase)





