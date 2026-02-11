FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    libpcap-dev \
    tcpdump \
    net-tools \
    iputils-ping \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Make scanner executable
RUN chmod +x netscanner.py

# Set environment
ENV PYTHONUNBUFFERED=1

# Default command
ENTRYPOINT ["python", "netscanner.py"]
CMD ["--help"]
