import logging
import os
import time

import psutil
from fastapi import FastAPI
from prometheus_client import (
    Counter,
    Gauge,
    make_asgi_app,
)

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename="logs/application.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

app = FastAPI(title="Observability IQ")

REQUESTS = Counter(
    "observability_requests_total",
    "Total application requests",
)

CPU = Gauge(
    "system_cpu_percent",
    "System CPU utilization percentage",
)

MEMORY = Gauge(
    "system_memory_percent",
    "System memory utilization percentage",
)

app.mount("/metrics", make_asgi_app())


@app.get("/")
def home():
    REQUESTS.inc()
    logging.info("Home endpoint accessed")

    return {
        "project": "Observability IQ",
        "status": "running",
        "timestamp": time.time(),
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/system")
def system_metrics():
    cpu = psutil.cpu_percent(interval=0.2)
    memory = psutil.virtual_memory().percent

    CPU.set(cpu)
    MEMORY.set(memory)

    logging.info(
        "System metrics collected: CPU=%s%% MEMORY=%s%%",
        cpu,
        memory,
    )

    return {
        "cpu_percent": cpu,
        "memory_percent": memory,
    }


@app.get("/simulate-error")
def simulate_error():
    logging.error("Simulated application error detected")

    return {
        "status": "error_simulated",
        "message": "Test error recorded in application logs",
    }
