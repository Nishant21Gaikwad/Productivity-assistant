FROM python:3.12-slim

# System dependencies (Supervisord for process management)
RUN apt-get update && apt-get install -y --no-install-recommends \
    supervisor \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Initialize data directories
RUN mkdir -p /app/data
RUN python -c "import sys; sys.path.insert(0, '.'); from db.init_db import ensure_tables; ensure_tables()"

# Expose Streamlit port (Cloud Run standard)
EXPOSE 8080

# Production environment
ENV PYTHONUNBUFFERED=1
ENV ENV=production
ENV BACKEND_URL=http://localhost:8000
ENV PORT=8080

# Create supervisord.conf
RUN echo "[supervisord]\nnodaemon=true\nuser=root\nlogfile=/dev/stdout\nlogfile_maxbytes=0\npidfile=/tmp/supervisord.pid\n\n[program:fastapi]\ncommand=python run.py\ndirectory=/app\nautostart=true\nautorestart=true\nstdout_logfile=/dev/stdout\nstdout_logfile_maxbytes=0\nstderr_logfile=/dev/stderr\nstderr_logfile_maxbytes=0\nenvironment=PORT=\"8000\",ENV=\"production\"\n\n[program:streamlit]\ncommand=streamlit run frontend/app.py --server.port=8080 --server.address=0.0.0.0 --server.headless=true --browser.gatherUsageStats=false --server.enableXsrfProtection=false --server.enableCORS=false\ndirectory=/app\nautostart=true\nautorestart=true\nstdout_logfile=/dev/stdout\nstdout_logfile_maxbytes=0\nstderr_logfile=/dev/stderr\nstderr_logfile_maxbytes=0\nenvironment=BACKEND_URL=\"http://localhost:8000\"" > /app/supervisord.conf

# Start supervisord to run both FastAPI and Streamlit
CMD ["supervisord", "-c", "/app/supervisord.conf"]
