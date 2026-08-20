FROM python:3.11-slim
 
WORKDIR /app

# Create non-root user and group
RUN groupadd -g 1001 sentinel && \
    useradd -u 1001 -g sentinel -m -s /bin/bash sentinel

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend application and set ownership
COPY --chown=sentinel:sentinel . .

USER sentinel

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
