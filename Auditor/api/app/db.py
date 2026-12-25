import os
from sqlalchemy import URL, create_engine


def create_db_engine():
    return create_engine(URL.create("mysql+pymysql", username=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"], host=os.getenv("DB_HOST", "db"), database=os.environ["DB_NAME"], query={"charset": "utf8mb4"}), pool_pre_ping=True, connect_args={"connect_timeout": 3, "read_timeout": 3, "write_timeout": 3})
