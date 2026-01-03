#!/bin/bash
set -e

mkdir -p \
  /var/log/manticore \
  /var/run/manticore \
  /var/lib/manticore/data \
  /var/lib/manticore/binlog

echo "🚀 Запуск Manticore Search..."

# Запускаем Manticore в фоне ВРЕМЕННО
searchd --config /etc/manticoresearch/manticore.conf --nodetach &
MANTICORE_PID=$!

echo "⏳ Ожидание готовности Manticore..."

for i in {1..20}; do
    if curl -s http://localhost:9308/sql -d "SHOW TABLES" > /dev/null 2>&1; then
        echo "✅ Manticore готов"
        break
    fi
    sleep 1
done

if ! curl -s http://localhost:9308/sql -d "SHOW TABLES" > /dev/null; then
    echo "❌ Manticore не поднялся"
    exit 1
fi

echo "📦 Запуск индексации HTML..."
if python3 /create_index.py; then
    echo "✅ Индексация завершена"
else
    echo "⚠ Индексация завершилась с ошибками"
fi

echo "📡 Manticore работает"

# Передаём управление searchd (важно для сигналов)
wait $MANTICORE_PID

