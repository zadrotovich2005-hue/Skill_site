FROM python:3.13.5

ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN mkdir -p /root/.config/pip/ && \
    echo "[global]" > /root/.config/pip/pip.conf && \
    echo "trusted-host = pypi.org files.pythonhosted.org pypi.python.org" >> /root/.config/pip/pip.conf

COPY requirements.txt requirements.txt

RUN pip install --upgrade pip
RUN pip install -r requirements.txt

COPY new_site .

CMD ["gunicorn", "new_site.wsgi:application", "--bind", "0.0.0.0:8000"]