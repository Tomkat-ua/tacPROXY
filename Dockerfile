
FROM python:3-slim
LABEL authors="Tomkat"

WORKDIR /app
COPY requirements.txt /app/
RUN pip install -r requirements.txt

COPY log_conf.ini /app/
COPY *.py /app/
COPY .env /app/
COPY start.sh /app/

CMD ["/app/start.sh"]
