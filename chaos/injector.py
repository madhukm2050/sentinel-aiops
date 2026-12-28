import random
import time
from uuid import uuid4
from services.producer import AlertProducer
from services.schema import IncidentAlert


def inject_db_pool_storm(producer: AlertProducer, burst_count: int = 8):
    """
    Root cause: inventory-svc exhausts PostgreSQL connection pool.
    Effect: Triggers a storm of cascading timeout alerts in order-svc and payment-svc.
    """
    trace_id = f"tr-{uuid4().hex[:10]}"
    print(f"\n[CHAOS] Injecting DB Connection Pool Storm (trace_id={trace_id})...")

    root_alert = IncidentAlert(
        service="inventory-svc",
        severity="CRITICAL",
        error_type="DBConnectionPoolExhausted",
        message="PostgreSQL connection pool exhausted (100/100 active connections).",
        stack_trace="psycopg2.pool.PoolError: connection pool exhausted at db/pool.py:84",
        metrics={"db_active_conns": 100.0, "latency_ms": 5200.0, "error_rate": 0.85},
        trace_id=trace_id,
    )
    producer.send_alert(root_alert)

    for i in range(burst_count):
        svc = random.choice(["order-svc", "payment-svc"])
        cascade_alert = IncidentAlert(
            service=svc,
            severity="ERROR",
            error_type="UpstreamTimeoutError",
            message=f"Timeout waiting for inventory-svc /api/v1/reserve (attempt {i + 1})",
            stack_trace="httpx.ReadTimeout: timed out after 5000ms calling http://inventory-svc:8080/reserve",
            metrics={"latency_ms": round(5000.0 + random.uniform(10, 400), 2), "error_rate": 0.62},
            trace_id=trace_id,
        )
        producer.send_alert(cascade_alert)
        time.sleep(0.15)


def inject_oom_kill(producer: AlertProducer):
    """Root cause: Memory leak in payment-svc causing container OOMKill."""
    print("\n[CHAOS] Injecting OOMKilled Memory Leak...")
    alert = IncidentAlert(
        service="payment-svc",
        severity="CRITICAL",
        error_type="OOMKilled",
        message="Container payment-svc-7d9f terminated with exit code 137 (OOMKilled).",
        stack_trace="kernel: Out of memory: Killed process 412 (python) total-vm:2048MB",
        metrics={"memory_pct": 99.8, "cpu_pct": 45.0, "restarts_5m": 3.0},
        trace_id=f"tr-{uuid4().hex[:10]}",
    )
    producer.send_alert(alert)


if __name__ == "__main__":
    producer = AlertProducer()
    inject_db_pool_storm(producer, burst_count=8)
    time.sleep(1)
    inject_oom_kill(producer)
    producer.flush()
    print("\n[CHAOS] All fault scenarios injected.")