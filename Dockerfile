# Small, official Python base image
FROM python:3.12-slim

# Everything from here happens inside /app in the container
WORKDIR /app

# Copy dependency list first and install -- this is a caching trick.
# Docker caches each instruction as a layer. As long as requirements.txt
# doesn't change, Docker reuses the cached "pip install" layer instead of
# re-running it every time you change app.py. Saves a lot of rebuild time.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Now copy the actual application code
COPY app.py .

# Documents which port the app listens on (doesn't actually publish it --
# that happens with -p at "docker run" time)
EXPOSE 5000

CMD ["python", "app.py"]
