FROM node:22-slim

RUN apt-get update && apt-get install -y \
    curl \
    python3 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY package*.json ./

RUN npm install

COPY . .

# Ensure scripts directory exists for the watchdog if you decide to use it
RUN mkdir -p /app/scripts

ENV NODE_ENV=production

# Start the watchdog, which will manage the bot
CMD ["python3", "scripts/watchdog.py"]
