FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r  requirements.txt

COPY health_checker.py .

CMD ["python","health_checker.py"]

