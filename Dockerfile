FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY server.py .
COPY .env .

# Expose port (FastMCP uses 8000 by default for SSE)
EXPOSE 8000

# Run the server
# host 0.0.0.0 is crucial for Docker/Railway
CMD ["fastmcp", "run", "server.py", "--transport", "sse", "--host", "0.0.0.0", "--port", "8000"]
