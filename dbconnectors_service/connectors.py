import json
from sqlalchemy import text
from sqlalchemy.engine import URL
from sqlalchemy import create_engine

SUPPORTED = ['mysql', 'mssql']

def build_sqlalchemy_url(conn):
    db_type = conn.get('db_type')
    user = conn.get('username') or ''
    pwd = conn.get('password') or ''
    host = conn.get('host') or '127.0.0.1'
    port = conn.get('port')
    database = conn.get('database_name') or ''

    if db_type == 'mysql':
        port = port or 3306
        return f"mysql+pymysql://{user}:{pwd}@{host}:{port}/{database}"
    if db_type == 'mssql':
        # Use ODBC driver; caller must ensure driver name is valid on host
        port_part = f",{port}" if port else ''
        driver = conn.get('properties', {}).get('odbc_driver', 'ODBC Driver 17 for SQL Server')
        return f"mssql+pyodbc://{user}:{pwd}@{host}{port_part}/{database}?driver={driver}"

    raise RuntimeError('Unsupported db_type: %s' % db_type)


class DBConnection:
    def __init__(self, conn_meta):
        self.meta = conn_meta
        self.url = build_sqlalchemy_url(conn_meta)
        self.engine = create_engine(self.url, pool_pre_ping=True)

    def execute(self, query, params=None, timeout=None):
        with self.engine.connect() as c:
            if timeout:
                c = c.execution_options(timeout=timeout)
            res = c.execute(text(query), params or {})
            # fetch all
            rows = [dict(r) for r in res]
            cols = res.keys()
            return {'columns': list(cols), 'rows': rows}

    def list_tables(self):
        # naive implementation: use information_schema for mysql
        db_type = self.meta.get('db_type')
        with self.engine.connect() as c:
            if db_type == 'mysql':
                q = text("SELECT TABLE_SCHEMA, TABLE_NAME FROM information_schema.tables WHERE table_type='BASE TABLE' AND table_schema=:db")
                db = self.meta.get('database_name')
                res = c.execute(q, {'db': db})
                return [dict(r) for r in res]
            # fallback: use SQLAlchemy inspector
            from sqlalchemy import inspect
            insp = inspect(self.engine)
            return [{'table_name': t} for t in insp.get_table_names()]
