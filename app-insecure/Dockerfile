FROM python:3.7-slim
ENV DB_PASSWORD=SuperSecret123
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app.py .
EXPOSE 8080
CMD ["python","-m","flask","run","--host=0.0.0.0","--port=8080"]
