FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY core.py .
COPY templates/ ./templates/
ENV FLASK_APP=core.py
EXPOSE 5000 9100
CMD ["gunicorn", "-w", "1", "-b", "0.0.0.0:5000", "core:app"]