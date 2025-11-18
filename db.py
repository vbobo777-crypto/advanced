import psycopg2
import params as pa
from sqlalchemy import create_engine
import os
import sys
import pandas as pd
import pdb



conn_string = 'postgresql://' + pa.user + ":" + pa.password + "@" + pa.host + ":" + str(pa.port) + "/" + pa.dbname




def StatisticsDownloader():
    query = f""" SELECT * FROM input."DemandStatistics" """
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Coordi = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()

    return Coordi

def StationDownloader():
    query = f""" SELECT "WeatherStationId", "Longitude", "Latitude", "AreaId" FROM input."RefWeatherStation" """
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Coordi = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()

    return Coordi



def HolidayDownloader(CalId):
    query = """ SELECT * FROM input."Holidays" where "CalendarId"='%s' """ % (CalId)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Holiday = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()

    return Holiday



def PredDownloader(Variable,TargetDB, Area,Begin,End):

    #query = """ SELECT * FROM mkt."OcctoDemandActual" where "DateTime" = '2022-01-01 13:00:00' """

    query = """ SELECT "ModelId", "FcstDT", "AreaId","DeliveryDT", "%s" FROM fcst."%s" where "AreaId" = '%s' AND  "FcstDT" >=  '%s' AND "FcstDT" <= '%s' """ \
            % (Variable, TargetDB, Area, Begin, End)

    alchemyEngine = create_engine(conn_string) # ,connect_args={'options':'-csearch_path={}'.format(pa.dbschema)}
    dbConnection = alchemyEngine.connect()
    Demand = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()

    return Demand




def TrainDownloader(TargetDB, Area,ListName, TargetList, Begin,End):

    #query = """ SELECT * FROM mkt."OcctoDemandActual" where "DateTime" = '2022-01-01 13:00:00' """
    query = """ SELECT "DeliveryDT", "MW" FROM "%s"."%s" where "AreaId" = '%s' AND "%s" = '%s' 
    AND  "DeliveryDT" >=  '%s' AND "DeliveryDT" <= '%s' """ \
            % ("input", TargetDB, Area ,ListName,TargetList, Begin, End)

    alchemyEngine = create_engine(conn_string) # ,connect_args={'options':'-csearch_path={}'.format(pa.dbschema)}
    dbConnection = alchemyEngine.connect()
    Demand = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()

    return Demand





def EconHistDownloader(Begin,End,EconType):
    query = """ SELECT * FROM "%s"."%s" where  "EndDate" >= '%s'  AND "StartDate" <= '%s' AND "EconHistId"= '%s'  """   % ("input", "EconHist",Begin, End, EconType)
    alchemyEngine = create_engine(conn_string) # ,connect_args={'options':'-csearch_path={}'.format(pa.dbschema)}
    dbConnection = alchemyEngine.connect()
    Econ = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Econ


def EconHistListDownloader(ModelId):
    query = """ SELECT * FROM "%s"."%s" where  "EconHistId"= '%s'  """   % ("input", "EconHistList",ModelId)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Econ = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Econ


def EconDownloader(Table, Var,EconType):
    query = """ SELECT * FROM "%s"."%s" where "%s"='%s' """ % ("input",Table,Var,EconType)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Econ = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Econ


# TODO: Yearly
def EconFcstDownloader(Begin,End, EconType):
    query = """ SELECT * FROM "%s"."%s" where "EndDate" >=  '%s' AND "StartDate" <= '%s'AND "EconFcstId"= '%s'  """ % ("input", "EconFcst",Begin, End, EconType)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Econ = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Econ






def ResultDownloader(OutputDBNAME, RunId, Today, AreaId, From, To):
    query = """ SELECT * FROM output."%s" where  "RunId" =  '%s' AND "FcstDT" = '%s' """ \
            """ AND "AreaId"='%s' AND "DeliveryDT" >= TIMESTAMP '%s' AND "DeliveryDT" <= TIMESTAMP '%s'  """ % (OutputDBNAME,RunId, Today, AreaId, From, To)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Output = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Output




def RunMgmtDownloader(ModelId):
    query = """ SELECT * FROM output."RunMgmt" where  "RunId" =  '%s'  """ % (ModelId)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Output = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Output




def ModelMgmtDownloader(ModelId):
    query = """ SELECT * FROM model."ModelMgmt" where  "ModelId" =  '%s'  """ % (ModelId)
    alchemyEngine = create_engine(conn_string) # ,connect_args={'options':'-csearch_path={}'.format(pa.dbschema)}
    dbConnection = alchemyEngine.connect()
    Output = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Output



def WeatherMgmtDownloader(ModelId):
    query = """ SELECT * FROM input."WeatherMgmt" where  "WeatherId" =  '%s'  """ % (ModelId)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Output = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Output



def DemandMgmtDownloader(LoadHistId):
    query = """ SELECT * FROM input."LoadHistList" where  "LoadHistId" =  '%s'  """ % (LoadHistId)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Output = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Output


def RenewableMgmtDownloader(RenewableHistId):
    query = """ SELECT * FROM input."RenewableHistList" where  "RenewableHistId" =  '%s'  """ % (RenewableHistId)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Output = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Output


def EconMgmtDownloader(ModelId):
    query = """ SELECT * FROM input."EconMgmt" where  "EconId" =  '%s'  """ % (ModelId)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Output = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Output


def EconFcstListDownloader(ModelId):
    query= """ SELECT * FROM input."EconFcstList" where "EconFcstId" = '%s' """ % (ModelId)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Output = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Output

def EconHistListDownloader(ModelId):
    query = """ SELECT * FROM input."EconHistList" where  "EconHistId" =  '%s'  """ % (ModelId)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Output = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Output


def WeatherVarDownloader(ModelId):
    query =  """ SELECT * FROM input."WeatherVariable" where  "WeatherVarId" =  '%s'  """ % (ModelId)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Output = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Output






def EconSettingDownloader():
    query = f""" SELECT "EconId", "EconScn", "Type", "Interval" FROM input."Econ"  """
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Output = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Output



def RefCalendarDownloader():
    query = f""" SELECT "CalendarId", "CalendarName", "LocalName" , "Type" FROM input."RefCalendar"  """
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Output = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()
    return Output










def ModelConfigDownloader(ModelId):
    query = """ SELECT "ModelId", "WeatherMapId", "EconScn" FROM model."ModelConfiguration" where  "ModelId" =  '%s'  """ % (ModelId)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Demand = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()

    return Demand



def MapWeatherDownloader(AreaId, WeatherMap):
    query = """ SELECT "WeatherMapId", "AreaId", "WeatherStationId", "Weight" FROM model."MapWeatherStation" """ \
            """ where  "AreaId" =  '%s' AND "WeatherMapId" =  '%s'  """ % (AreaId, WeatherMap)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Demand = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()

    return Demand



def AllWeatherDownloader(WeatherMap):
    query = """ SELECT "WeatherMapId", "AreaId", "WeatherStationId", "Weight" FROM model."MapWeatherStation" """ \
            """ where  "WeatherMapId" =  '%s'  """ % (WeatherMap)
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Demand = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()

    return Demand

# Always >= and <=
def Existing(DBNAME,Content, TargetA, TargetB):
    query = f"""select EXISTS(select * from "%s" where "%s" >= TIMESTAMP '%s' """ \
            f"""AND "%s" <= TIMESTAMP '%s')""" % (DBNAME, Content, TargetA, Content,TargetB)
    return query




def WeatherDownloader(DBNAME, VAR,DR,WeatherVarName,WeatherId):

    # Extra explanation thank you
    Lower = DR[0]
    Upper = DR[1]
    WeatherStationId = DR[2]


    query = """SELECT * from weather."%s" where "WeatherStationId" = %d AND "%s" = %d AND "%s" >= '%s' AND "%s" <= '%s'   """ \
            % (DBNAME, WeatherStationId, WeatherVarName,WeatherId, VAR, Lower, VAR, Upper)

    # query = """SELECT * from weather."%s" where "WeatherStationId" = %d AND "%s" >= '%s' AND "%s" <= '%s'   """ \
    #         % (DBNAME, WeatherId, VAR, Lower, VAR, Upper)

    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    TempWeather = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()

    return TempWeather










# Always >= and <=
def Existing(DBNAME,Content, TargetA, TargetB):
    query = f"""select EXISTS(select * from "%s" where "%s" >= TIMESTAMP '%s' """ \
            f"""AND "%s" <= TIMESTAMP '%s')""" % (DBNAME, Content, TargetA, Content,TargetB)
    return query


def Counting(DBNAME, Content, TargetA, TargetB):
    query = f"""select count(*) from "%s" where "%s" >= TIMESTAMP '%s'""" \
            f"""AND "%s" <= TIMESTAMP '%s'""" % (DBNAME,Content,TargetA,Content, TargetB)

    return query


def NullTesting(DBNAME, Content, TargetA, TargetB):
    query = f"""select EXISTS(select * from "%s" where "%s" >= TIMESTAMP '%s' """ \
            f"""AND "%s" <= TIMESTAMP '%s' """ \
            f"""AND not ("%s" is not null))""" % (DBNAME,Content,TargetA, Content,TargetB,DBNAME)
    return query



def Deleting(DBNAME, Content, TargetA, TargetB):
    query = f"""delete from "%s" where "%s" >= TIMESTAMP '%s' AND "%s" <= TIMESTAMP '%s' """ \
            % (DBNAME,Content, TargetA, Content,TargetB)
    return query


def DeletingPRED(DBNAME, Content, TargetA, TargetB,Area):
    query = f"""delete from "%s"."%s" where "RunId"='%s' AND  "AreaId"='%s' AND "%s" >= TIMESTAMP '%s' AND "%s" <= TIMESTAMP '%s' """ \
            % ("output",DBNAME,pa.RunId,Area,Content, TargetA, Content,TargetB)
    return query


def DirectUpload(DBNAME,cur,FullPath,Data,Columns):

    Data.to_csv(FullPath, index=False, header=False)
    f = open(FullPath, 'r')
    cur.copy_from(f, DBNAME, sep=',',columns=Columns)
    f.close()

    # Remove
    os.remove(FullPath)

    return cur


def UploadManager(Data, dday, dday2, Type, Content, NRows):

    Ideal = pa.Ideal[Type]
    DataRows=len(Data)

    # DB Info DB name, Data File, Data Column
    DBNAME = pa.DBNAME[Type]
    UploadFile = pa.UploadFile[Type]
    Col = pa.Columns[Type]

    conn = psycopg2.connect(host=pa.host, dbname=pa.dbname, user=pa.user, password=pa.password,
                            port=pa.port, options="-c search_path=weather,model,input,output")

    # Check with issue time
    cur = conn.cursor()
    cur.execute(Existing(DBNAME,Content,dday, dday2))
    Exists = cur.fetchone()[0]

    if Exists == True:
        cur = conn.cursor()
        cur.execute(Counting(DBNAME, Content,dday, dday2))
        NumberOfRows = cur.fetchone()[0]




        if NumberOfRows == Ideal:  # Perfect case
            cur = conn.cursor()
            cur.execute(NullTesting(DBNAME, Content,dday, dday2))
            NullCheck = cur.fetchone()[0]

            # There is null
            if NullCheck == True:
                ORDER = "DELETE"  # There are null values
                print(ORDER,Ideal, NumberOfRows, DataRows, NRows, "There are null data, so please delete old data and insert new one.")

            else:
                ORDER = "PASS"
                print(ORDER,Ideal,NumberOfRows, DataRows, NRows, "Ideal Case. The length of new and old data are equal and good.")






        elif NumberOfRows == NRows:  # This is our best, so it is not bad
            cur = conn.cursor()
            cur.execute(NullTesting(DBNAME, Content,dday, dday2))
            NullCheck = cur.fetchone()[0]

            # There is null
            if NullCheck == True:
                ORDER = "DELETE"  # There are null values
                print(ORDER, Ideal,NumberOfRows, DataRows, NRows,"There are null data, so please delete old data and insert new one.")

            else:
                ORDER = "PASS"
                print(ORDER,Ideal, NumberOfRows, DataRows, NRows, "Perfect Case. The length of new and old data are equal and good.")


        elif DataRows == Ideal:  # Input is perfect
            ORDER = "DELETE"
            print(ORDER, Ideal,NumberOfRows, DataRows, NRows, "New data is ideal, so just delete old one and insert new one.")

        elif (NumberOfRows < DataRows) & (DataRows == NRows):
            ORDER = "DELETE"
            print(ORDER, Ideal, NumberOfRows, DataRows,NRows, "We got what we should've get. New one is better.")

        elif (NumberOfRows >= DataRows) & (DataRows == NRows): # Self Satisfy
            ORDER = "DELETE"
            print(ORDER, Ideal,NumberOfRows, DataRows,NRows, "I am invinsible. Start from the beginning. Come on!")

        else:
            ORDER = "PASS"
            print(ORDER, Ideal,NumberOfRows, DataRows,NRows, "This is a rare case. Do nothing")

    elif Exists == False:
        ORDER = "DELETE"  # There is no data
        print(ORDER, Ideal, DataRows, NRows, "There is no data, so please insert the new data regardless of its length.")

    else:
        ORDER = "PASS"  # Please go safely

    # OverRide
    if Type == 'WFOR':
        ORDER='DELETE'
        print("Overide for WFOR. Receive the most recent")

    if ORDER == "INSERT":
        cur = DirectUpload(DBNAME, cur, UploadFile, Data, Col)  # Uploading

    elif ORDER == "DELETE":
        cur.execute(Deleting(DBNAME, Content,dday,dday2))
        cur = DirectUpload(DBNAME, cur, UploadFile, Data, Col)

    conn.commit()
    cur.close()
    conn.close()


    return []





def UploadManagerPRED(Data, dday, dday2, Param, Content,Area):

    # DB Info DB name, Data File, Data Column
    TimeDiff = Param['ForecastEndDate']- Param['ForecastStartDate']
    TimeDiffHour = TimeDiff.total_seconds()/3600+24
    
    
    Type = Param['ModelGroup']
    RunId = Param['RunId']
    Ideal = pa.Ideal[Type]
    OutputDBNAME = pa.OutputDBNAME[Type]
    UploadFile = pa.UploadFile[Type]+'_'+str(RunId)+'.csv'
    Col = pa.Columns[Type]
    if len(Data)==TimeDiffHour:
        conn = psycopg2.connect(host=pa.host, dbname=pa.dbname, user=pa.user, password=pa.password,
                                port=pa.port, options="-c search_path=weather,model,input,output")

        # Check with issue time
        cur = conn.cursor()
        cur.execute(DeletingPRED(OutputDBNAME, Content,dday,dday2,Area))
        cur = DirectUpload(OutputDBNAME, cur, UploadFile, Data, Col)

        conn.commit()
        cur.close()
        conn.close()

        print(dday, dday2,"Area" ,Area, "Uploading is compete")


    else:
        raise KeyError("We have not enough forecasting results.")

    return []























def ModelDownloader():
    query = f""" SELECT * FROM fcst."RefModel" """
    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Models = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()

    return Models




def ModelUpdating(PP):

    # Model Upload
    ModelName=PP['Machine']+'_'+PP['Structure']
    SampleModel=[PP['Machine'],PP['Structure'], PP["Accuracy"]]

    PreviousModels=ModelDownloader()

    if len(PreviousModels) == 0:
        Action = "UPLOAD"
        ModelId=0

    else:
        # Duplicate Test
        PreviousModels['Temp'] = PreviousModels['ModelGroup'] + '_' + PreviousModels['ModelName']
        ModelNameE = pa.Gen + '_' + ModelName
        SelectModel=PreviousModels[(PreviousModels['Temp']==ModelNameE)]

        if len(SelectModel)==0:
            MaximumNumber = max(PreviousModels['ModelId'])
            ModelId = MaximumNumber + 1
            Action = "UPLOAD"

        else:
            print("There is a model already, so just return the model id.")
            ModelId = SelectModel.ModelId.values[0]
            Action = "PASS"


    if Action == "UPLOAD":

        conn = psycopg2.connect(host=pa.host, dbname=pa.dbname, user=pa.user, password=pa.password,
                                port=pa.port, options="-c search_path=weather,model,input,output")

        cur = conn.cursor()
        query = f"""INSERT INTO "RefModel" ("ModelId","ModelGroup","ModelName","ModelDescription") 
                values ('%s','%s','%s','%s') """ % (ModelId,pa.Gen, ModelName, ' ')
        cur.execute(query)

        conn.commit()
        cur.close()
        conn.close()

        print("Upload: ", SampleModel, "for ", PP["FcstDT"])

    else:
        print("Do not upload the model.")




    return ModelId



