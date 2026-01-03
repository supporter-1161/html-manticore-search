#!/usr/bin/env python3
import requests
import json

# Проверяем подключение к Manticore
url = "http://localhost:9308"

try:
    # Проверяем статус
    print("Проверка статуса Manticore...")
    response = requests.get(f"{url}/status", timeout=5)
    print(f"Статус: {response.status_code}")
    print(f"Ответ: {response.text[:100]}")
    
    # Пробуем выполнить простой SQL запрос
    print("\nПроверка SQL API...")
    sql = "SHOW TABLES"
    response = requests.post(
        f"{url}/sql",
        data=sql,
        headers={"Content-Type": "text/plain"},
        timeout=5
    )
    print(f"SQL статус: {response.status_code}")
    print(f"SQL ответ: {response.text}")
    
    # Пробуем поиск
    print("\nПроверка поиска...")
    search_data = {
        "index": "html_index",
        "query": {
            "match_all": {}
        },
        "limit": 5
    }
    response = requests.post(
        f"{url}/search",
        json=search_data,
        headers={"Content-Type": "application/json"},
        timeout=5
    )
    print(f"Поиск статус: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        total = result.get('hits', {}).get('total', 0)
        print(f"Найдено документов: {total}")
    
except Exception as e:
    print(f"Ошибка: {e}")
