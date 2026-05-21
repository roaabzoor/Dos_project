from flask import Flask, jsonify
import requests

app = Flask(__name__)

catalog_servers = [
    "http://catalog:5001",
    "http://catalog_2:5001"
]

order_servers = [
    "http://order:5002",
    "http://order_2:5002"
]

catalog_index = 0
order_index = 0

cache = {}
search_cache = {}


@app.route("/")
def home():
    print("[HOME REQUEST]", flush=True)
    return "Frontend working correctly!"


# SEARCH
@app.route('/search/<topic>')
def search(topic):
    global catalog_index

    print(f"\n[SEARCH REQUEST] topic = {topic}", flush=True)

    if topic in search_cache:
        print("[SEARCH CACHE HIT]", flush=True)
        return jsonify(search_cache[topic])

    print("[SEARCH CACHE MISS]", flush=True)

    server = catalog_servers[catalog_index]
    catalog_index = (catalog_index + 1) % len(catalog_servers)

    print(f"[FORWARDING SEARCH] -> {server}", flush=True)

    try:
        resp = requests.get(f"{server}/search/{topic}", timeout=3)
        print(f"[RESPONSE STATUS] {resp.status_code}", flush=True)

        data = resp.json()

    except Exception as e:
        print(f"[ERROR SEARCH] {e}", flush=True)
        return jsonify({"error": "catalog unreachable"}), 500

    search_cache[topic] = data
    print(f"[SEARCH DONE] {len(data)} items", flush=True)

    return jsonify(data)


# INFO
@app.route('/info/<int:id>')
def info(id):
    global catalog_index

    print(f"\n[INFO REQUEST] id = {id}", flush=True)

    if id in cache:
        print("[CACHE HIT]", flush=True)
        return jsonify(cache[id])

    print("[CACHE MISS]", flush=True)

    server = catalog_servers[catalog_index]
    catalog_index = (catalog_index + 1) % len(catalog_servers)

    print(f"[FORWARDING INFO] -> {server}", flush=True)

    try:
        resp = requests.get(f"{server}/info/{id}", timeout=3)
        print(f"[RESPONSE STATUS] {resp.status_code}", flush=True)

        data = resp.json()

    except Exception as e:
        print(f"[ERROR INFO] {e}", flush=True)
        return jsonify({"error": "catalog unreachable"}), 500

    cache[id] = data
    print(f"[CACHE STORE] id {id}", flush=True)

    return jsonify(data)


# PURCHASE
@app.route('/purchase/<int:id>', methods=['POST'])
def purchase(id):
    global order_index

    print(f"\n[PURCHASE REQUEST] id = {id}", flush=True)

    server = order_servers[order_index]
    order_index = (order_index + 1) % len(order_servers)

    print(f"[FORWARDING PURCHASE] -> {server}", flush=True)

    try:
        resp = requests.post(f"{server}/purchase/{id}", timeout=3)
        print(f"[RESPONSE STATUS] {resp.status_code}", flush=True)

        result = resp.json()

    except Exception as e:
        print(f"[ERROR PURCHASE] {e}", flush=True)
        return jsonify({"error": "order unreachable"}), 500

    cache.pop(id, None)
    search_cache.clear()

    print("[CACHE CLEARED]", flush=True)

    return jsonify(result)


if __name__ == "__main__":
    print("[FRONTEND STARTED]", flush=True)
    app.run(host="0.0.0.0", port=5000)