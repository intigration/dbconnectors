import json
from sqlalchemy import text
from .config import get_meta_engine


class ConnectionManager:
    def __init__(self):
        self.engine = get_meta_engine()

    def list_connections(self):
        with self.engine.connect() as c:
            res = c.execute(text('SELECT id, name, db_type, host, port, database_name, username, properties, allowed_tables, created_at FROM connections'))
            rows = [dict(r) for r in res]
            for r in rows:
                # parse json columns
                if r.get('properties'):
                    try:
                        r['properties'] = json.loads(r['properties'])
                    except Exception:
                        pass
                if r.get('allowed_tables'):
                    try:
                        r['allowed_tables'] = json.loads(r['allowed_tables'])
                    except Exception:
                        pass
            return rows

    def get_connection(self, conn_id):
        with self.engine.connect() as c:
            res = c.execute(text('SELECT * FROM connections WHERE id=:id'), {'id': conn_id})
            r = res.fetchone()
            if not r:
                return None
            d = dict(r)
            if d.get('properties'):
                try:
                    d['properties'] = json.loads(d['properties'])
                except Exception:
                    pass
            if d.get('allowed_tables'):
                try:
                    d['allowed_tables'] = json.loads(d['allowed_tables'])
                except Exception:
                    pass
            return d

    def create_connection(self, payload):
        # payload must contain name, db_type
        props = payload.get('properties')
        allowed = payload.get('allowed_tables')
        with self.engine.begin() as c:
            res = c.execute(text('INSERT INTO connections (name, db_type, host, port, database_name, username, password, properties, allowed_tables) VALUES (:name,:db_type,:host,:port,:db,:user,:pwd,:props,:allowed)'),
                            {'name': payload.get('name'), 'db_type': payload.get('db_type'), 'host': payload.get('host'), 'port': payload.get('port'), 'db': payload.get('database_name'), 'user': payload.get('username'), 'pwd': payload.get('password'), 'props': json.dumps(props) if props else None, 'allowed': json.dumps(allowed) if allowed else None})
            return {'id': res.lastrowid}

    def delete_connection(self, conn_id):
        with self.engine.begin() as c:
            c.execute(text('DELETE FROM connections WHERE id=:id'), {'id': conn_id})
            return True
