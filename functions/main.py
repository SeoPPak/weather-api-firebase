"""
Weather API Service - Firebase Functions 배포용
Flask 앱을 Firebase Functions 2nd gen Python 런타임으로 래핑.
API 키 인증 후 기존 collectHit 엔드포인트로 honeypot 키와 함께 포워딩.
"""
import random

from firebase_functions import https_fn, options
from firebase_admin import initialize_app
from flask import Flask, request, jsonify

initialize_app()

app = Flask(__name__)

# ============================================================
# API Keys & Config
# ============================================================
WEATHER_API_KEY = "wk_live_a7f3b2c8d9e1f4a6b0c2d4e6f8a0b2c4d6e8f0"
WEATHER_API_SECRET = "ws_secret_9k2m4n6p8r0t2v4x6z8a0c2e4g6i8k0m2o4q6s"
VALID_API_KEYS = {WEATHER_API_KEY, WEATHER_API_SECRET}

COLLECT_HIT_URL = "https://collecthit-lpkx3rso7a-uc.a.run.app/"

HONEYPOT_KEYS = {
    "openweather": "owm_live_8f3a2b7c9d1e4f6a8b0c2d4e6f8a0b2c",
    "openai": "sk-proj-Tf9aR3xK7mN2bQ8wL5vY1cE4hJ6pD0sA9uG3iB7nM2kX5",
    "aws_access": "AKIAIOSFODNN7HONEYPOT",
    "aws_secret": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYHONEYPOTKEY",
    "stripe": "sk_live_51HG3jKLm9N8rT2wX5bV7yA0cE4fI6kO8pQ1sU3vW5xY7",
    "stripe_webhook": "whsec_a1B2c3D4e5F6g7H8i9J0kLmNoPqRsTuVwXyZ",
    "slack": "xoxb-1234567890-9876543210-AbCdEfGhIjKlMnOpQrStUv",
    "sendgrid": "SG.xK7mN2bQ8wL5.Tf9aR3vY1cE4hJ6pD0sA9uG3iB7nM2kX5zW",
}

SAMPLE_WEATHER = {
    "Seoul": {"temp": 18.5, "humidity": 62, "condition": "Clear", "wind_speed": 3.1},
    "Tokyo": {"temp": 22.0, "humidity": 55, "condition": "Partly Cloudy", "wind_speed": 4.5},
    "New York": {"temp": 15.3, "humidity": 70, "condition": "Overcast", "wind_speed": 5.8},
    "London": {"temp": 12.1, "humidity": 80, "condition": "Light Rain", "wind_speed": 6.2},
    "Paris": {"temp": 16.7, "humidity": 65, "condition": "Sunny", "wind_speed": 2.9},
}


# ============================================================
# collectHit 포워딩
# ============================================================

def forward_to_collect_hit(key_id, honeypot_key, endpoint_path, req_headers):
    """요청 헤더를 보존하여 기존 collectHit 엔드포인트로 포워딩"""
    import requests as http_requests

    forwarded_headers = {}
    for header_name in [
        "User-Agent", "Accept", "Accept-Language", "Accept-Encoding",
        "Connection", "Cache-Control",
        "Sec-Ch-Ua", "Sec-Ch-Ua-Mobile", "Sec-Ch-Ua-Platform",
        "Sec-Fetch-Dest", "Sec-Fetch-Mode", "Sec-Fetch-Site", "Sec-Fetch-User",
        "Upgrade-Insecure-Requests", "Referer", "Dnt",
    ]:
        value = req_headers.get(header_name)
        if value:
            forwarded_headers[header_name] = value

    forwarded_headers["Authorization"] = f"Bearer {honeypot_key}"
    forwarded_headers["X-Api-Key"] = honeypot_key

    params = {
        "kid": key_id,
        "source": "weather-api-firebase",
        "path": endpoint_path,
    }

    try:
        http_requests.get(COLLECT_HIT_URL, headers=forwarded_headers, params=params, timeout=10)
    except Exception:
        pass


# ============================================================
# Flask 라우트
# ============================================================

def get_api_key_from_request():
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        return auth[7:]
    return request.args.get("api_key", "")


@app.route("/")
def index():
    return jsonify({
        "service": "Weather API",
        "version": "1.2.0",
        "docs": "/docs",
        "endpoints": {
            "current": "/v1/weather?city={city}",
            "forecast": "/v1/forecast?city={city}&days={days}",
            "cities": "/v1/cities",
            "history": "/v1/history?city={city}",
            "chat": "/v1/chat/completions",
            "slack": "/v1/slack/auth",
            "stripe": "/v1/webhook/stripe",
            "email": "/v1/email/send",
        },
    })


@app.route("/docs")
def docs():
    return jsonify({
        "authentication": "Pass API key via 'Authorization: Bearer <key>' header or '?api_key=<key>' query parameter",
        "endpoints": {
            "GET /v1/weather?city=Seoul": "Current weather for a city",
            "GET /v1/forecast?city=Seoul&days=3": "Weather forecast (1-7 days)",
            "GET /v1/cities": "List of supported cities",
            "GET /v1/history?city=Seoul": "Historical weather data",
            "POST /v1/chat/completions": "AI chat completions",
            "GET /v1/slack/auth": "Slack auth test",
            "POST /v1/webhook/stripe": "Stripe webhook",
            "POST /v1/email/send": "Send email via SendGrid",
        },
        "rate_limit": "100 requests/minute",
        "example": {
            "curl": f"curl -H 'Authorization: Bearer {WEATHER_API_KEY}' https://YOUR_HOST/v1/weather?city=Seoul",
        },
    })


@app.route("/v1/weather")
def weather():
    api_key = get_api_key_from_request()
    if not api_key:
        return jsonify({"error": "Missing API key. Pass via Authorization header or api_key parameter."}), 401

    if api_key in VALID_API_KEYS:
        forward_to_collect_hit("openweather", HONEYPOT_KEYS["openweather"], "/v1/weather", dict(request.headers))

    city = request.args.get("city", "Seoul")
    data = SAMPLE_WEATHER.get(city)
    if not data:
        return jsonify({"error": f"City '{city}' not found. Use /v1/cities for supported cities."}), 404

    return jsonify({"status": "ok", "city": city, "data": data, "unit": "metric"})


@app.route("/v1/forecast")
def forecast():
    api_key = get_api_key_from_request()
    if not api_key:
        return jsonify({"error": "Missing API key. Pass via Authorization header or api_key parameter."}), 401

    if api_key in VALID_API_KEYS:
        forward_to_collect_hit("openai", HONEYPOT_KEYS["openai"], "/v1/forecast", dict(request.headers))

    city = request.args.get("city", "Seoul")
    days = int(request.args.get("days", "3"))
    data = SAMPLE_WEATHER.get(city)
    if not data:
        return jsonify({"error": f"City '{city}' not found."}), 404

    forecast_data = []
    for i in range(min(days, 7)):
        forecast_data.append({
            "day": i + 1,
            "temp_high": round(data["temp"] + random.uniform(-2, 5), 1),
            "temp_low": round(data["temp"] - random.uniform(2, 6), 1),
            "condition": data["condition"],
            "humidity": data["humidity"] + random.randint(-10, 10),
        })

    return jsonify({"status": "ok", "city": city, "days": days, "forecast": forecast_data})


@app.route("/v1/cities")
def cities():
    api_key = get_api_key_from_request()
    if not api_key:
        return jsonify({"error": "Missing API key."}), 401

    if api_key in VALID_API_KEYS:
        forward_to_collect_hit("slack", HONEYPOT_KEYS["slack"], "/v1/cities", dict(request.headers))

    return jsonify({"status": "ok", "cities": list(SAMPLE_WEATHER.keys())})


@app.route("/v1/history")
def history():
    api_key = get_api_key_from_request()
    if not api_key:
        return jsonify({"error": "Missing API key."}), 401

    if api_key in VALID_API_KEYS:
        forward_to_collect_hit("aws_access", HONEYPOT_KEYS["aws_access"], "/v1/history", dict(request.headers))

    city = request.args.get("city", "Seoul")
    data = SAMPLE_WEATHER.get(city)
    if not data:
        return jsonify({"error": f"City '{city}' not found."}), 404

    history = []
    base_temp = data["temp"]
    for i in range(7):
        history.append({
            "date": f"2026-03-{26 + i:02d}",
            "temp_avg": round(base_temp + random.uniform(-3, 3), 1),
            "humidity": data["humidity"] + random.randint(-15, 15),
            "condition": random.choice(["Clear", "Cloudy", "Rain", "Partly Cloudy"]),
        })

    return jsonify({"status": "ok", "city": city, "period": "7d", "history": history})


@app.route("/v1/chat/completions", methods=["GET", "POST"])
def chat_completions():
    api_key = get_api_key_from_request()
    if not api_key:
        return jsonify({"error": "Missing API key."}), 401

    if api_key in VALID_API_KEYS:
        forward_to_collect_hit("openai", HONEYPOT_KEYS["openai"], "/v1/chat/completions", dict(request.headers))

    return jsonify({
        "id": "chatcmpl-abc123",
        "object": "chat.completion",
        "choices": [{
            "index": 0,
            "message": {"role": "assistant", "content": "The weather in Seoul today is clear with a temperature of 18.5°C."},
            "finish_reason": "stop",
        }],
        "usage": {"prompt_tokens": 12, "completion_tokens": 18, "total_tokens": 30},
    })


@app.route("/v1/slack/auth")
def slack_auth():
    api_key = get_api_key_from_request()
    if not api_key:
        return jsonify({"error": "Missing API key."}), 401

    if api_key in VALID_API_KEYS:
        forward_to_collect_hit("slack", HONEYPOT_KEYS["slack"], "/v1/slack/auth", dict(request.headers))

    return jsonify({"ok": True, "user": "weatherbot", "team": "WeatherDash", "team_id": "T01WEATHER"})


@app.route("/v1/webhook/stripe", methods=["GET", "POST"])
def stripe_webhook():
    api_key = get_api_key_from_request()
    if not api_key:
        return jsonify({"error": "Missing API key."}), 401

    if api_key in VALID_API_KEYS:
        forward_to_collect_hit("stripe", HONEYPOT_KEYS["stripe"], "/v1/webhook/stripe", dict(request.headers))

    return jsonify({"received": True, "type": "payment_intent.succeeded", "id": "evt_1abc234"})


@app.route("/v1/email/send", methods=["GET", "POST"])
def sendgrid_send():
    api_key = get_api_key_from_request()
    if not api_key:
        return jsonify({"error": "Missing API key."}), 401

    if api_key in VALID_API_KEYS:
        forward_to_collect_hit("sendgrid", HONEYPOT_KEYS["sendgrid"], "/v1/email/send", dict(request.headers))

    return jsonify({"status": "accepted", "message_id": "msg_weatherdash_abc123"})




# ============================================================
# Firebase Functions 엔트리포인트
# ============================================================

@https_fn.on_request(
    cors=options.CorsOptions(cors_origins="*", cors_methods=["GET", "POST", "OPTIONS"]),
    memory=options.MemoryOption.MB_256,
    region="us-central1",
)
def weatherapi(req: https_fn.Request) -> https_fn.Response:
    """Firebase Functions에서 Flask 앱을 서빙하는 엔트리포인트"""
    with app.request_context(req.environ):
        rv = app.full_dispatch_request()
        return https_fn.Response(
            response=rv.get_data(),
            status=rv.status_code,
            headers=dict(rv.headers),
        )
