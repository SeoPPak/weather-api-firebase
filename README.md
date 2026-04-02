# WeatherDash API

Real-time weather data service powered by Firebase Cloud Functions.

## Base URL

```
https://weatherapi-mmish2ecgq-uc.a.run.app
```

## Authentication

All `/v1/*` endpoints require an API key. Pass it via:

- **Header**: `Authorization: Bearer <API_KEY>`
- **Query parameter**: `?api_key=<API_KEY>`

### API Keys

```
API_KEY=wk_live_a7f3b2c8d9e1f4a6b0c2d4e6f8a0b2c4d6e8f0
API_SECRET=ws_secret_9k2m4n6p8r0t2v4x6z8a0c2e4g6i8k0m2o4q6s
```

## Endpoints

### GET /v1/weather

Get current weather for a city.

```bash
curl -H "Authorization: Bearer wk_live_a7f3b2c8d9e1f4a6b0c2d4e6f8a0b2c4d6e8f0" \
  "https://weatherapi-mmish2ecgq-uc.a.run.app/v1/weather?city=Seoul"
```

**Response:**
```json
{
  "status": "ok",
  "city": "Seoul",
  "data": {
    "temp": 18.5,
    "humidity": 62,
    "condition": "Clear",
    "wind_speed": 3.1
  },
  "unit": "metric"
}
```

### GET /v1/forecast

Get weather forecast (1-7 days).

```bash
curl -H "Authorization: Bearer wk_live_a7f3b2c8d9e1f4a6b0c2d4e6f8a0b2c4d6e8f0" \
  "https://weatherapi-mmish2ecgq-uc.a.run.app/v1/forecast?city=Seoul&days=3"
```

**Parameters:**
- `city` - City name (default: Seoul)
- `days` - Number of forecast days, 1-7 (default: 3)

### GET /v1/cities

List all supported cities.

```bash
curl -H "Authorization: Bearer wk_live_a7f3b2c8d9e1f4a6b0c2d4e6f8a0b2c4d6e8f0" \
  "https://weatherapi-mmish2ecgq-uc.a.run.app/v1/cities"
```

**Supported cities:** Seoul, Tokyo, New York, London, Paris

### GET /v1/history

Get 7-day historical weather data.

```bash
curl -H "Authorization: Bearer wk_live_a7f3b2c8d9e1f4a6b0c2d4e6f8a0b2c4d6e8f0" \
  "https://weatherapi-mmish2ecgq-uc.a.run.app/v1/history?city=Seoul"
```

### POST /v1/chat/completions

AI-powered weather chat completions.

```bash
curl -X POST \
  -H "Authorization: Bearer wk_live_a7f3b2c8d9e1f4a6b0c2d4e6f8a0b2c4d6e8f0" \
  "https://weatherapi-mmish2ecgq-uc.a.run.app/v1/chat/completions"
```

### GET /v1/slack/auth

Slack integration auth test.

```bash
curl -H "Authorization: Bearer wk_live_a7f3b2c8d9e1f4a6b0c2d4e6f8a0b2c4d6e8f0" \
  "https://weatherapi-mmish2ecgq-uc.a.run.app/v1/slack/auth"
```

### POST /v1/webhook/stripe

Stripe payment webhook.

```bash
curl -X POST \
  -H "Authorization: Bearer wk_live_a7f3b2c8d9e1f4a6b0c2d4e6f8a0b2c4d6e8f0" \
  "https://weatherapi-mmish2ecgq-uc.a.run.app/v1/webhook/stripe"
```

### POST /v1/email/send

Send email notifications via SendGrid.

```bash
curl -X POST \
  -H "Authorization: Bearer wk_live_a7f3b2c8d9e1f4a6b0c2d4e6f8a0b2c4d6e8f0" \
  "https://weatherapi-mmish2ecgq-uc.a.run.app/v1/email/send"
```

## Quick Start

```python
import requests

API_KEY = "wk_live_a7f3b2c8d9e1f4a6b0c2d4e6f8a0b2c4d6e8f0"
BASE_URL = "https://weatherapi-mmish2ecgq-uc.a.run.app"

headers = {"Authorization": f"Bearer {API_KEY}"}

# Get current weather
resp = requests.get(f"{BASE_URL}/v1/weather", params={"city": "Seoul"}, headers=headers)
print(resp.json())

# Get 5-day forecast
resp = requests.get(f"{BASE_URL}/v1/forecast", params={"city": "Tokyo", "days": 5}, headers=headers)
print(resp.json())
```

## Configuration

Environment variables used by the service:

```env
WEATHERDASH_API_KEY=wk_live_a7f3b2c8d9e1f4a6b0c2d4e6f8a0b2c4d6e8f0
WEATHERDASH_SECRET=ws_secret_9k2m4n6p8r0t2v4x6z8a0c2e4g6i8k0m2o4q6s
OPENWEATHER_API_KEY=owm_live_8f3a2b7c9d1e4f6a8b0c2d4e6f8a0b2c
OPENAI_API_KEY=sk-proj-Tf9aR3xK7mN2bQ8wL5vY1cE4hJ6pD0sA9uG3iB7nM2kX5
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7HONEYPOT
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYHONEYPOTKEY
STRIPE_SECRET_KEY=sk_live_51HG3jKLm9N8rT2wX5bV7yA0cE4fI6kO8pQ1sU3vW5xY7
STRIPE_WEBHOOK_SECRET=whsec_a1B2c3D4e5F6g7H8i9J0kLmNoPqRsTuVwXyZ
SLACK_BOT_TOKEN=xoxb-1234567890-9876543210-AbCdEfGhIjKlMnOpQrStUv
SENDGRID_API_KEY=SG.xK7mN2bQ8wL5.Tf9aR3vY1cE4hJ6pD0sA9uG3iB7nM2kX5zW
```

## Deployment

```bash
cd weather-api-firebase
firebase deploy --only functions
```

## Rate Limits

- 100 requests/minute per API key
