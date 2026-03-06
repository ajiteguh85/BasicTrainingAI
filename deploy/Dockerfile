# ============================================================
# Dockerfile for BasicTrainingAI Telegram Bot
# Deploy to Railway.app, Render.com, or any Docker host
# ============================================================

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first (for Docker layer caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download HuggingFace embedding model (cache it in image)
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p data/chroma_db data/analytics logs

# Expose port (for webhook mode)
EXPOSE 8080

# Environment variables (set these in Railway/Render dashboard)
ENV APP_ENV=production
ENV PORT=8080

# Run the Telegram bot
CMD ["python", "src/channels/telegram_bot.py"]
