FROM python:3.13.5

ENV PYTHONUNBUFFERED=1

WORKDIR /app

# 1. Настраиваем защиту для pip (это обойдет ошибку SSL)
RUN mkdir -p /root/.config/pip/ && \
    echo "[global]" > /root/.config/pip/pip.conf && \
    echo "trusted-host = pypi.org files.pythonhosted.org pypi.python.org" >> /root/.config/pip/pip.conf

# 2. Копируем файл, который мы только что сгенерировали на Windows
COPY requirements.txt ./

# 3. Обновляем pip и устанавливаем все пакеты
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# 4. Копируем весь остальной код проекта
COPY new_site .

CMD ["gunicorn", "new_site.wsgi:application", "--bind", "0.0.0.0:8000"]
