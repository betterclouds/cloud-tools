"""Hello Cloud - a minimal AWS smoke-test dashboard.

Serves a dashboard page and a JSON status endpoint that surfaces EC2
instance metadata (via IMDSv2), the caller's source IP, and basic
timing info so a freshly-built AWS environment can be sanity checked.
"""
import socket
import time

import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

IMDS_BASE = "http://169.254.169.254/latest"
IMDS_TIMEOUT = 1.0  # seconds - fail fast when not running on EC2

_metadata_cache = None
_metadata_cache_time = 0
METADATA_TTL_SECONDS = 300


def _fetch_imds_token():
    resp = requests.put(
        f"{IMDS_BASE}/api/token",
        headers={"X-aws-ec2-metadata-token-ttl-seconds": "21600"},
        timeout=IMDS_TIMEOUT,
    )
    resp.raise_for_status()
    return resp.text


def _fetch_imds_value(path, token):
    resp = requests.get(
        f"{IMDS_BASE}/{path}",
        headers={"X-aws-ec2-metadata-token": token},
        timeout=IMDS_TIMEOUT,
    )
    resp.raise_for_status()
    return resp.text


def fetch_instance_metadata():
    """Fetch EC2 instance metadata via IMDSv2. Falls back to placeholders
    if not running on EC2 (e.g. local development)."""
    try:
        token = _fetch_imds_token()
        return {
            "instance_id": _fetch_imds_value("meta-data/instance-id", token),
            "region": _fetch_imds_value("meta-data/placement/region", token),
            "server_ip": _fetch_imds_value("meta-data/local-ipv4", token),
            "hostname": _fetch_imds_value("meta-data/hostname", token),
            "source": "ec2-imds",
        }
    except (requests.RequestException, OSError):
        return {
            "instance_id": "not available (not running on EC2)",
            "region": "not available (not running on EC2)",
            "server_ip": _fallback_server_ip(),
            "hostname": socket.gethostname(),
            "source": "local-fallback",
        }


def _fallback_server_ip():
    try:
        return socket.gethostbyname(socket.gethostname())
    except socket.gaierror:
        return "unknown"


def get_instance_metadata():
    """Return cached instance metadata, refreshing it every METADATA_TTL_SECONDS."""
    global _metadata_cache, _metadata_cache_time
    now = time.monotonic()
    if _metadata_cache is None or (now - _metadata_cache_time) > METADATA_TTL_SECONDS:
        _metadata_cache = fetch_instance_metadata()
        _metadata_cache_time = now
    return _metadata_cache


def get_client_ip():
    """Prefer the leftmost address in X-Forwarded-For (original client),
    falling back to the direct connection's remote address."""
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.remote_addr


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/status")
def api_status():
    start = time.monotonic()
    metadata = get_instance_metadata()
    server_processing_ms = round((time.monotonic() - start) * 1000, 2)

    return jsonify(
        {
            "server_ip": metadata["server_ip"],
            "region": metadata["region"],
            "your_ip": get_client_ip(),
            "hostname": metadata["hostname"],
            "instance_id": metadata["instance_id"],
            "server_processing_ms": server_processing_ms,
            "metadata_source": metadata["source"],
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
