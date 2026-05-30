# DBConnectors Service

Small RESTful DB Connectors service that stores connection metadata and executes queries against configured databases.

Features:
- Store connection definitions (name, type, host, port, credentials, allowed tables)
- Execute queries against configured connections and return results as JSON
- Metadata storage in MySQL (schema provided)
- Extensible connector backends (MySQL, MS SQL via ODBC, others)

Quick start

1. Create metadata DB (MySQL) and run the SQL in `metadata.sql`.
2. Create a virtualenv and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

3. Configure environment variables (create a `.env` file):

```
META_DB_URL=mysql+pymysql://meta_user:meta_pass@127.0.0.1:3306/dbconnectors_meta
FLASK_ENV=development
```

4. Run the service:

```bash
python -m dbconnectors_service.server
```

API endpoints
- `POST /api/connections` — create connection (JSON payload)
- `GET /api/connections` — list connections
- `GET /api/connections/<id>` — get connection
- `DELETE /api/connections/<id>` — delete connection
- `POST /api/connections/<id>/execute` — execute query (JSON: {"query":"SELECT ..."})
