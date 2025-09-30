# Use a specific, slim Python version for a smaller and more predictable environment
FROM python:3.11-slim

# Create a non-root user for security purposes
RUN useradd -m -u 1000 user

# Switch to the new user for all subsequent commands
USER user

# Add the user's local bin directory to the PATH to find installed packages
ENV PATH="/home/user/.local/bin:$PATH"

# Set the working directory inside the container
WORKDIR /app

# Copy and install dependencies as the non-root user
COPY --chown=user ./requirements.txt requirements.txt
RUN pip install --no-cache-dir --upgrade -r requirements.txt

# Copy the rest of the application files into the container
COPY --chown=user . /app

# Expose the port Streamlit will run on
EXPOSE 7860

# Start the Streamlit app, making it accessible outside the container
CMD ["streamlit", "run", "src/app.py", "--server.port=7860", "--server.address=0.0.0.0"]

