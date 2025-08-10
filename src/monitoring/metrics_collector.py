"""
Application Metrics Collector.

This module defines and manages application metrics using the Prometheus
client library. These metrics can be exposed via an endpoint for scraping
by a Prometheus server.
"""
from prometheus_client import Counter, Gauge, Histogram, Summary
from fastapi import Request, Response
from prometheus_client import generate_latest, REGISTRY, CONTENT_TYPE_LATEST

# --- Metric Definitions ---

# Use a prefix for all custom metrics to avoid clashes.
PREFIX = "stockai_trader"

# Counter: A metric that only increases. Good for request counts.
API_REQUESTS_TOTAL = Counter(
    f"{PREFIX}_api_requests_total",
    "Total number of API requests handled.",
    ["method", "endpoint", "status_code"]
)

# Gauge: A metric that can go up and down. Good for current states.
ACTIVE_USERS_GAUGE = Gauge(
    f"{PREFIX}_active_users",
    "Number of currently active users."
)
CPU_USAGE_GAUGE = Gauge(
    f"{PREFIX}_cpu_usage_percent",
    "Current CPU usage of the application."
)

# Histogram: Tracks the distribution of observations in configurable buckets.
# Good for request latencies.
API_REQUEST_LATENCY_SECONDS = Histogram(
    f"{PREFIX}_api_request_latency_seconds",
    "Latency of API requests in seconds.",
    ["method", "endpoint"]
)

# Summary: Similar to Histogram but calculates configurable quantiles.
# Can be more resource-intensive.
TRADE_VALUE_SUMMARY = Summary(
    f"{PREFIX}_trade_value_usd",
    "Summary of executed trade values in USD."
)


# --- FastAPI Middleware and Endpoint ---

async def prometheus_metrics_middleware(request: Request, call_next):
    """
    A FastAPI middleware to automatically track API request metrics.
    """
    endpoint = request.url.path
    method = request.method

    with API_REQUEST_LATENCY_SECONDS.labels(method=method, endpoint=endpoint).time():
        response = await call_next(request)

    status_code = response.status_code
    API_REQUESTS_TOTAL.labels(method=method, endpoint=endpoint, status_code=status_code).inc()

    return response

def create_metrics_endpoint():
    """
    Creates a FastAPI endpoint that exposes the collected metrics.

    Returns:
        A FastAPI Response object with the latest Prometheus metrics.
    """
    def metrics_endpoint():
        return Response(
            content=generate_latest(REGISTRY),
            media_type=CONTENT_TYPE_LATEST
        )
    return metrics_endpoint

# --- Example Usage in main.py ---
#
# from src.monitoring.metrics_collector import prometheus_metrics_middleware, create_metrics_endpoint
#
# app.add_middleware(BaseHTTPMiddleware, dispatch=prometheus_metrics_middleware)
#
# metrics_app = create_metrics_endpoint()
# app.add_route("/metrics", metrics_app)
#
#
# --- Example of incrementing a custom metric ---
#
# def on_user_login(user_id):
#     ACTIVE_USERS_GAUGE.inc()
#
# def on_user_logout(user_id):
#     ACTIVE_USERS_GAUGE.dec()
#
# def execute_trade(value_usd):
#     TRADE_VALUE_SUMMARY.observe(value_usd)
#
# import psutil # to get cpu usage
# def update_system_metrics():
#     CPU_USAGE_GAUGE.set(psutil.cpu_percent())
#
