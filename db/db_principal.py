import os
import mysql.connector
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

# =========================
# CONEXÃO MYSQL
# =========================
def conectar_mysql():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DB"),
        port=int(os.getenv("MYSQL_PORT"))
    )

# =========================
# CONEXÃO POSTGRESQL
# =========================
def conectar_m_postgres():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_M_HOST"),
        user=os.getenv("POSTGRES_M_USER"),
        password=os.getenv("POSTGRES_M_PASSWORD"),
        database=os.getenv("POSTGRES_M_DB"),
        port=int(os.getenv("POSTGRES_M_PORT"))
    )


def conectar_t_postgres():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_T_HOST"),
        user=os.getenv("POSTGRES_T_USER"),
        password=os.getenv("POSTGRES_T_PASSWORD"),
        database=os.getenv("POSTGRES_T_DB"),
        port=int(os.getenv("POSTGRES_T_PORT"))
    )