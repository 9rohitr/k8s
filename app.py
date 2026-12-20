from flask import Flask, jsonify
import datetime
import socket
import os
import psycopg2

app = Flask(__name__)

def get_db_connection():
    # Note: DB_HOST defaults to 'db' -- that's the service name from
    # docker-compose.yml, not a real hostname. Docker's internal DNS
    # resolves it to the Postgres container's IP automatically.
    return psycopg2.connect(
        host=os.environ.get('DB_HOST', 'db'),
        dbname=os.environ.get('DB_NAME', 'appdb'),
        user=os.environ.get('DB_USER', 'appuser'),
        password=os.environ.get('DB_PASSWORD', 'devpassword'),
        port=os.environ.get('DB_PORT', '5432')
    )

@app.route('/health')
def health():
    """Used later by Kubernetes liveness/readiness probes."""
    return jsonify(status="ok"), 200

@app.route('/db-check')
def db_check():
    """Proves the app container can actually reach the db container."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT version();')
        version = cur.fetchone()[0]
        cur.close()
        conn.close()
        return jsonify(status="connected", postgres_version=version), 200
    except Exception as e:
        return jsonify(status="error", detail=str(e)), 500

@app.route('/data')
def data():
    return jsonify(
        message="Hello from inside a container!",
        hostname=socket.gethostname(),  # useful later: shows which pod/replica answered
        timestamp=datetime.datetime.utcnow().isoformat()
    )

if __name__ == '__main__':
    # host='0.0.0.0' is required -- 127.0.0.1 would only be reachable
    # from inside the container itself, not from your browser.
    app.run(host='0.0.0.0', port=5000)