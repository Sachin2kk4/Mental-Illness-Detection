FROM python:3.9

# Create a non-root user (Hugging Face requires this for security)
RUN useradd -m -u 1000 user
USER user
ENV PATH="/home/user/.local/bin:$PATH"

WORKDIR /app

# Copy requirements and install
COPY --chown=user backend/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy all required code
COPY --chown=user backend/ backend/
COPY --chown=user models/ models/
COPY --chown=user utils/ utils/

# Change working directory to backend
WORKDIR /app/backend

# Expose port 7860 required by Hugging Face
EXPOSE 7860

# Run Flask on port 7860
CMD ["python", "app.py"]
