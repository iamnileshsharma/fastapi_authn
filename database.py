import pymysql
import os
from dotenv import load_dotenv


def database_connect():     # Method to connect with a database, returns a connection object or error message if the connection fails.
    load_dotenv()
    db_password = str(os.getenv('db_password'))
    try:
        conn = pymysql.connect(
            host="localhost",
            port=3306,
            user="root",
            password=db_password,
            database="expense_tracker",
            cursorclass=pymysql.cursors.DictCursor
        )
        return conn
    except Exception as e:
        return None


def get_db():
    conn=database_connect()
    if conn:
        yield conn
    else:
        yield None


def create_user_table():
    conn = database_connect()
    if not conn:
        print('Unable to connect to the database')
        return None
    else:
        cur = conn.cursor()
        try:
            cur.execute('''create table if not exists users (
                        id int auto_increment not null primary key,
                        username varchar(20),
                        email varchar(40),
                        password varchar(100)
                        );'''
                        )  
        except Exception as e:
            print(f"Unable to  create table {e}")
            return None
        finally:
            cur.close()
            conn.close()