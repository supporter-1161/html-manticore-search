import os
import sys
import json
import requests
from bs4 import BeautifulSoup

DATA_DIR = "/data/html"
MANTICORE_URL = "http://localhost:9308"
INDEX_NAME = "html_index"


def list_html_files():
    files = []
    for root, _, filenames in os.walk(DATA_DIR):
        for name in filenames:
            if name.lower().endswith(".html"):
                files.append(os.path.join(root, name))
    return sorted(files)


def parse_html_file(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    text = soup.get_text(separator=" ", strip=True)

    return {
        "title": title,
        "content": text,
        "url": os.path.basename(path),
    }


def parse_files(files):
    docs = []
    total = len(files)

    for i, path in enumerate(files, 1):
        print(f"[{i}/{total}] {os.path.basename(path)}")
        try:
            doc = parse_html_file(path)
            docs.append(doc)
        except Exception as e:
            print(f"⚠ Ошибка парсинга {path}: {e}")

    return docs


def bulk_insert(docs):
    lines = []

    for doc in docs:
        lines.append(json.dumps({
            "insert": {
                "table": INDEX_NAME,
                "doc": doc
            }
        }))

    body = "\n".join(lines) + "\n"

    r = requests.post(
        f"{MANTICORE_URL}/bulk",
        data=body,
        headers={
            "Content-Type": "application/x-ndjson"
        },
        timeout=30
    )

    if r.status_code != 200:
        print(f"❌ Bulk insert failed: {r.text}")
        return False

    print("✅ Индексация завершена")
    return True


def main():
    print("📦 Запуск индексации HTML...")
    print("=" * 50)
    print("🚀 Начало индексации HTML")
    print(f"📂 Директория: {DATA_DIR}")
    print(f"🔗 Manticore: {MANTICORE_URL}")
    print("=" * 50)

    files = list_html_files()
    print(f"📁 Найдено файлов: {len(files)}")

    if not files:
        print("⚠ Нет файлов для индексации")
        return 1

    docs = parse_files(files)

    print(f"📦 Отправка {len(docs)} документов в Manticore...")
    ok = bulk_insert(docs)

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
