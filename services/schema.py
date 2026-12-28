from datetime import datetime, timezone
from typing import Dict, Optional
from uuid import uuid4
from pydantic import BaseModel, Field


class IncidentAlert(BaseModel):
    alert_id: str = Field(default_factory=lambda: f"ALT-{uuid4().hex[:8].upper()}")
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    service: str                # e.g., "order-svc", "payment-svc", "inventory-svc"
    severity: str               # "CRITICAL", "ERROR", "WARNING"
    error_type: str             # e.g., "DBConnectionPoolExhausted", "OOMKilled"
    message: str                # Human-readable error summary
    stack_trace: str            # Raw log/traceback snippet
    metrics: Dict[str, float]   # e.g., {"cpu_pct": 94.2, "latency_ms": 4800.0}
    trace_id: Optional[str] = None