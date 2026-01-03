FROM manticoresearch/manticore:latest

# Устанавливаем Python и необходимые пакеты
RUN apt-get update && apt-get install -y \
  python3 \
  python3-pip \
  curl \
  wget \
  && rm -rf /var/lib/apt/lists/*

# Устанавливаем Python пакеты через pip
# RUN pip3 install requests beautifulsoup4
RUN python3 -m pip install --no-cache-dir \
  --break-system-packages \
  requests beautifulsoup4 lxml


# Копируем конфигурационные файлы
COPY manticore.conf /etc/manticoresearch/manticore.conf
COPY create_index.py /create_index.py
COPY entrypoint.sh /entrypoint.sh

# Даем права на выполнение скриптов
RUN chmod +x /entrypoint.sh /create_index.py

# Создаем необходимые директории
RUN mkdir -p /var/lib/manticore/data
RUN mkdir -p /var/log/manticore
RUN mkdir -p /var/run/manticore

# Указываем точку входа
ENTRYPOINT ["/entrypoint.sh"]
