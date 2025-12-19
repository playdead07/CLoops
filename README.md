# IP Geolocation Microservice

A microservice built with `cloops.microservices` SDK that provides geographic information for IP addresses.

Built using the `cloops.microservices` SDK pattern with decorator-based handler registration.

## SDK Note

The `cloops.microservices` Python package is not on PyPI. This repo includes a small local shim under `cloops/` that mirrors the documented SDK interface so the handler pattern matches what Connection Loops describes.

## Features

- Listens on NATS subject `ip.geolocation`
- Returns geolocation data (country, city, latitude, longitude) for given IP addresses
- Uses ip-api.com service (free tier)
- Graceful error handling for invalid IPs and API failures

## Setup

### Prerequisites

1. **NATS Server** must be running. You can install and run it using one of these methods:

   **Option A: Using Docker (Recommended)**
   ```bash
   docker run -p 4222:4222 -ti nats:latest
   ```

   **Option B: Download NATS Server**
   - Download from: https://github.com/nats-io/nats-server/releases
   - Extract and run: `nats-server.exe` (Windows) or `./nats-server` (Linux/Mac)

   **Option C: Using Homebrew (Mac)**
   ```bash
   brew install nats-server
   nats-server
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Running

1. Make sure NATS server is running on `nats://localhost:4222` (default). If `nats-server` is not on your PATH, you can also start it via Docker:
   ```bash
   docker run -p 4222:4222 nats
   ```

2. Start the microservice:
   ```bash
   python main.py
   ```

   You should see:
   ```
   Connected to NATS server
   Listening on subject: ip.geolocation
   Subscribed to ip.geolocation
   ```

## Testing

Test the service using NATS CLI: **NAT CLI MUST BE INSTALLED ON SYSTEM**

```bash
nats request ip.geolocation '{"ip": "8.8.8.8"}' | jq
```

## API Format

### Input
```json
{
  "ip": "8.8.8.8"
}
```

### Output
```json
{
  "ip": "8.8.8.8",
  "country": "United States",
  "city": "Mountain View",
  "latitude": 37.4056,
  "longitude": -122.0775
}
```

