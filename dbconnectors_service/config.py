import os
from sqlalchemy import create_engine

_meta_engine = None

def get_meta_engine():
    global _meta_engine
    if _meta_engine is None:
        db_url = os.environ.get('META_DB_URL')
        if not db_url:
            raise RuntimeError('META_DB_URL not set in environment')
        _meta_engine = create_engine(db_url, pool_pre_ping=True)
    return _meta_engine
