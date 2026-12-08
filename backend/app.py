import os, redis, psycopg2
from flask import Flask, jsonify

app = Flask(__name__)
cache = redis.Redis(host=os.getenv("REDIS_HOST", "redis-svc"), port=6379)

@app.route("/api/health")
def health():
    hits = cache.incr("hits")
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME", "appdb"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASS")
    )
    cur = conn.cursor()
    cur.execute("SELECT version();")
    db_ver = cur.fetchone()[0]
    cur.close()
    conn.close()
    return jsonify({"status": "ok", "redis_hits": hits, "postgres": db_ver})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
