from flask import Flask, request, render_template
import requests
import os

app = Flask(__name__)

MANTICORE_URL = os.getenv("MANTICORE_URL", "http://localhost:9308")


def search_manticore(query: str):
    query = query.strip().replace("'", "")
    if not query:
        return []

    sql = f"""
SELECT
  title,
  url,
  content,
  MAX(WEIGHT()) AS score
FROM html_index
WHERE MATCH('{query}')
GROUP BY url
ORDER BY score DESC
LIMIT 20;
"""

    r = requests.post(
        f"{MANTICORE_URL}/sql",
        data=sql.encode("utf-8"),
        headers={"Content-Type": "text/plain; charset=utf-8"},
        timeout=5
    )

    r.raise_for_status()
    data = r.json()

    results = []

    for hit in data.get("hits", {}).get("hits", []):
        src = hit["_source"]
        results.append({
            "title": src.get("title", ""),
            "url": src.get("url", ""),
            "content": src.get("content", ""),
            "score": hit.get("_score", 0) / 100.0  # чтобы было красиво
        })

    return results


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/search", methods=["GET"])
def search():
    query = request.args.get("q", "").strip()

    if not query:
        return render_template(
            "results.html",
            query="",
            results=[],
            message="Пустой поисковый запрос"
        )

    results = search_manticore(query)

    message = f"Найдено документов: {len(results)}" if results else None

    return render_template(
        "results.html",
        query=query,
        results=results,
        message=message
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)
