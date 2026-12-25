FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /app
RUN pip install --no-cache-dir "google-adk[a2a]==2.17.1" "a2a-sdk==1.4.1"
COPY server.py .
CMD ["python", "server.py"]
