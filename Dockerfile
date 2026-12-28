FROM python:3.13-slim

WORKDIR /clinpgx2sql

COPY src /clinpgx2sql/

ENTRYPOINT ["python", "-u", "/clinpgx2sql/main.py"]
