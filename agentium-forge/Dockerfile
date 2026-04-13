# Use a lightweight Python image
FROM python:3.11-slim

# Create a non-root user named 'agent'
RUN useradd -m -s /bin/bash agent

# Set the working directory
WORKDIR /workspace

# Install Python dependencies first
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Give the non-root user ownership of the workspace
RUN chown -R agent:agent /workspace

# Switch over to the restricted user
USER agent

# Command to run the application
CMD ["python", "main.py"]