import os
import json
from flask import Flask, request, jsonify, abort
from .manager import ConnectionManager
from .connectors import DBConnection

app = Flask(__name__)
mgr = ConnectionManager()


@app.route('/api/connections', methods=['GET'])
def list_connections():
    return jsonify(mgr.list_connections())


@app.route('/api/connections/<int:conn_id>', methods=['GET'])
def get_connection(conn_id):
    c = mgr.get_connection(conn_id)
    if not c:
        abort(404)
    # don't return password
    c.pop('password', None)
    return jsonify(c)


@app.route('/api/connections', methods=['POST'])
def create_connection():
    payload = request.get_json()
    if not payload or 'name' not in payload or 'db_type' not in payload:
        return jsonify({'error': 'name and db_type required'}), 400
    r = mgr.create_connection(payload)
    return jsonify(r), 201


@app.route('/api/connections/<int:conn_id>', methods=['DELETE'])
def delete_connection(conn_id):
    mgr.delete_connection(conn_id)
    return '', 204


@app.route('/api/connections/<int:conn_id>/execute', methods=['POST'])
def execute_query(conn_id):
    payload = request.get_json()
    if not payload or 'query' not in payload:
        return jsonify({'error': 'query required'}), 400
    conn_meta = mgr.get_connection(conn_id)
    if not conn_meta:
        abort(404)
    # enforce allowed_tables if configured
    allowed = conn_meta.get('allowed_tables') or []
    q = payload['query']
    if allowed:
        # naive check: ensure any referenced table is in allowed list
        lowered = q.lower()
        for tbl in allowed:
            if tbl.lower() in lowered:
                break
        else:
            return jsonify({'error': 'query references tables not in allowed_tables'}), 403

    dbconn = DBConnection(conn_meta)
    try:
        res = dbconn.execute(q)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    return jsonify(res)


def run():
    port = int(os.environ.get('DBCONNECTORS_PORT', 5002))
    app.run(host='0.0.0.0', port=port)


if __name__ == '__main__':
    run()
