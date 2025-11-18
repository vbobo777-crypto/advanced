import os
source = os.environ.get('SOURCE', r"C:\Users\keanu\Documents\smre2")  # 'postgres'  # 'localhost'
#source = os.environ.get('SOURCE', r"/home/keanu/smre2/")

import sys
sys.path.append(source)

import psycopg2
import sysparam as pa
from sqlalchemy import create_engine
from Tool import util as ut
import pandas as pd

conn_string = 'postgresql://' + pa.user + ":" + pa.password + "@" + pa.host + ":" + str(pa.port) + "/" + pa.dbname


# Always >= and <=
def Existing(DBNAME,Content, TargetA, TargetB):
    query = f"select EXISTS(select * from {DBNAME} where {Content} >= TIMESTAMP '%s' " \
            f"AND {Content} <= TIMESTAMP '%s')" % (TargetA, TargetB)
    return query


def Counting(DBNAME, Content, TargetA, TargetB):
    query = f"select count(*) from {DBNAME} where {Content} >= TIMESTAMP '%s'" \
            f"AND {Content} <= TIMESTAMP '%s'" % (TargetA, TargetB)

    return query


def NullTesting(DBNAME, Content, TargetA, TargetB):
    query = f"select EXISTS(select * from {DBNAME} where {Content} >= TIMESTAMP '%s' " \
            f"AND {Content} <= TIMESTAMP '%s' " \
            f"AND not ({DBNAME} is not null))" % (TargetA, TargetB)
    return query


def Deleting(DBNAME, Content, TargetA, TargetB):
    query = f"delete from {DBNAME} where {Content} >= TIMESTAMP '%s' AND {Content} <= TIMESTAMP '%s' " % (TargetA, TargetB)
    return query


def DirectUpload(DBNAME,cur,FullPath,Data,Columns):
    Data.to_csv(FullPath, index=False, header=False)
    f = open(FullPath, 'r')
    cur.copy_from(f, DBNAME, sep=',',columns=Columns)
    f.close()

    # Remove
    os.remove(FullPath)

    return cur


def WeatherDownloader(DBNAME, Var, Begin, End):

    query = f"select * from {DBNAME} " \
            f"where {Var} >= TIMESTAMP '%s' " \
            f"AND {Var} < TIMESTAMP '%s'" % (Begin, End)

    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    TempWeather = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()

    return TempWeather



def GenDownloader(Begin,End):

    query = f"select target, actual, site_id " \
            f"from app_collect_generation where target >= TIMESTAMP '%s' " \
            f"AND target <= TIMESTAMP '%s' " % (Begin, End)

    alchemyEngine = create_engine(conn_string)
    dbConnection = alchemyEngine.connect()
    Gen = pd.read_sql(query, con=dbConnection)
    dbConnection.close()
    alchemyEngine.dispose()

    return Gen



def UploadManager(Data, dday, dday2, Type, Content, NRows):

    Ideal = pa.Ideal[Type]
    DataRows=len(Data)

    # DB Info DB name, Data File, Data Column
    conn = psycopg2.connect(host=pa.host, dbname=pa.dbname, user=pa.user, password=pa.password, port=pa.port)
    DBNAME = pa.DBNAME[Type]
    UploadFile = pa.UploadFile[Type]
    Col = pa.Columns[Type]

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










        elif NumberOfRows == NRows:  # Intention Case, so it is not bad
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


        elif (NumberOfRows > 49 * (400+4*11)) & (Type == 'LDPS'): # Duplicated
            ORDER = "DELETE"
            print(ORDER, Ideal,NumberOfRows, DataRows,NRows, "There are duplicates.")

        elif (NumberOfRows == 49 * (4 * 11)) & (Type == 'LDPS') & (DataRows == 49 * (400)):
            ORDER = "INSERT"
            print(ORDER, Ideal,NumberOfRows, DataRows,NRows, "Here is additional data.")

        elif (NumberOfRows == 49 * (400)) & (Type == 'LDPS') & (DataRows == 49 * (4*11)):
            ORDER = "INSERT"
            print(ORDER, Ideal,NumberOfRows, DataRows,NRows, "Here is additional data.")

        elif (NumberOfRows < DataRows) & (DataRows == NRows):
            ORDER = "DELETE"
            print(ORDER, Ideal, NumberOfRows, DataRows,NRows, "New one is better.")

        elif (NumberOfRows >= DataRows) & (DataRows == NRows): # Self Satisfy
            ORDER = "INSERT"
            print(ORDER, Ideal,NumberOfRows, DataRows,NRows, "I am invinsible. Start from the beginning. Come on!")


        elif (NumberOfRows <= Ideal) & (NumberOfRows >= DataRows) & (Type == 'LDPS'):
            ORDER = "PASS"
            print(ORDER, Ideal,NumberOfRows, DataRows,NRows, "It is not perfect, but the length of new and old data are equal. There is nothing we can do about it.")

        else:
            ORDER = "PASS"
            print(ORDER, Ideal,NumberOfRows, DataRows,NRows, "This is a rare case. Do nothing")


    elif Exists == False:
        ORDER = "DELETE"  # There is no data
        print(ORDER, Ideal, DataRows, NRows, "There is no data, so please insert the new data regardless of its length.")

    else:
        ORDER = "PASS"  # Please go safely



    if ORDER == "INSERT":
        cur = DirectUpload(DBNAME, cur, UploadFile, Data, Col)  # Uploading

    elif ORDER == "DELETE":
        cur.execute(Deleting(DBNAME, Content,dday,dday2))
        cur = DirectUpload(DBNAME, cur, UploadFile, Data, Col)

    conn.commit()
    cur.close()
    conn.close()


    return []





def SubmissionExisting(Target, farm):
    query = f"select EXISTS(select * from app_expect_submission where target = TIMESTAMP '%s' " \
            f"And site_id = %s)" % (Target, farm)
    return query


def SubmissionDelete(Issue, farm, Name):
    query = f"delete from app_expect_generation where issue = TIMESTAMP '%s' " \
            f"And site_id = %s And name = '%s' " % (Issue, farm, Name)
    return query






















def SingleModeExisting(Target, farm, tr, te,machine,sep,shot):
    query = f"select EXISTS(select * from app_expect_forecast where target = TIMESTAMP '%s' " \
            f"And site_id = %s " \
            f"And traintype='%s' " \
            f"And testtype='%s' " \
            f"And machine='%s' And sep='%s' And shothour='%s')" % (Target, farm, tr, te,machine,sep, shot)
    return query





def ForecastChecker(Data,k):
    query = f"select predict from app_expect_forecast where target = TIMESTAMP '%s' " \
            f"AND site_id = %s AND traintype = '%s' AND testtype= '%s' AND machine = '%s' AND sep = '%s' " \
            f"AND shothour= %s  " % (Data.loc[k, 'target'],Data.loc[k, 'site_id'],Data.loc[k, 'traintype'],
                                     Data.loc[k, 'testtype'],Data.loc[k, 'machine'],Data.loc[k, 'sep'],
                                     Data.loc[k, 'shothour'])

    return query





def ForecastInsert(Data,k):
    query = "INSERT INTO app_expect_forecast (site_id,target,predict,traintype,testtype,machine,sep,shothour) " \
            "values (%s, TIMESTAMP '%s', %s, '%s', '%s', '%s', '%s', %s)" % (Data.loc[k,'site_id'],
                                                                             Data.loc[k,'target'],
                                                                             Data.loc[k,'predict'],
                                                                             Data.loc[k,'traintype'],
                                                                             Data.loc[k,'testtype'],
                                                                             Data.loc[k,'machine'],
                                                                             Data.loc[k,'sep'],
                                                                             Data.loc[k,'shothour']  )

    return query



def ForecastUpdate(Data,k):
    query = f"UPDATE app_expect_forecast SET predict = %s " \
            f"where target = TIMESTAMP '%s' AND site_id = %s AND traintype='%s' And testtype='%s' " \
            f"And machine='%s' And sep='%s' And shothour='%s' " % (Data.loc[k,'predict'],
                                                                   Data.loc[k,'target'],
                                                                   Data.loc[k,'site_id'],
                                                                   Data.loc[k,'traintype'],
                                                                   Data.loc[k,'testtype'],
                                                                   Data.loc[k,'machine'],
                                                                   Data.loc[k,'sep'],
                                                                   Data.loc[k,'shothour']  )
    return query

































def SubmissionUpload(farm, Target, Variable, Value):
    query = "INSERT INTO app_expect_submission (site_id,target, %s) " \
            "values (%s, TIMESTAMP '%s', %s)" % (Variable,farm,Target,Value)
    return query




def SubmissionUpdate(farm, Target, Variable, Value):
    query = f"UPDATE app_expect_submission SET %s = %s " \
            f"where target = TIMESTAMP '%s' " \
            f"AND site_id = %s " % (Variable,Value,Target,farm)
    return query












def GenActual(Target, farm):
    query = f"select actual from app_collect_generation where target = TIMESTAMP '%s' " \
            f"AND site_id = %s " % (Target, farm)
    return query



def GenAll(Target, farm):
    query = f"select * from app_collect_generation where target = TIMESTAMP '%s' " \
            f"AND site_id = %s " % (Target, farm)
    return query







def ForecastUpload(Variable, Data):
    query = f"UPDATE app_expect_forecast SET {Variable} = %s where target = TIMESTAMP '%s' " \
            f"AND site_id = %s AND traintype = '%s' AND testtype= '%s' AND machine = '%s' AND sep = '%s' " \
            f"AND shothour= %s  " % (Data.loc[0, Variable],Data.loc[0, 'target'],Data.loc[0, "site_id"],
                                     Data.loc[0, 'traintype'],
                                     Data.loc[0, 'testtype'],Data.loc[0, 'machine'],Data.loc[0, 'sep'],
                                     Data.loc[0, 'shothour'])

    return query




