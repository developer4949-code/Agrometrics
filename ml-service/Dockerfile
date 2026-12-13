FROM python:3.11-slim
WORKDIR /app
COPY ml-service/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch==2.2.2+cpu && pip install --no-cache-dir -r requirements.txt
COPY ml-service ./ml-service
COPY data-pipeline/processed ./data-pipeline/processed
EXPOSE 5000
CMD ["python", "ml-service/app.py"]

