from sqlalchemy import create_engine, URL

from config import (
    ORACLE_USER,
    ORACLE_PASSWORD,
    ORACLE_HOST,
    ORACLE_PORT,
    ORACLE_SERVICE_NAME
)

url = URL.create(
    drivername="oracle+oracledb",
    username=ORACLE_USER,
    password=ORACLE_PASSWORD,
    host=ORACLE_HOST,
    port=ORACLE_PORT,
    query={"service_name": ORACLE_SERVICE_NAME}
)
engine = create_engine(
    url,
    pool_pre_ping=True
)