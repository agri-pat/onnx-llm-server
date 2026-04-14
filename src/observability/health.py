"""Health check logic."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class HealthStatus(str, Enum):
    """Health status values."""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


@dataclass
class ComponentHealth:
    """Health status of a component."""

    name: str
    status: HealthStatus
    message: str = ""
    details: dict[str, Any] = field(default_factory=dict)
    last_check: datetime = field(default_factory=datetime.utcnow)


class HealthChecker:
    """Aggregates health status from multiple components."""

    def __init__(self):
        self._components: dict[str, ComponentHealth] = {}

    def register(self, component: ComponentHealth) -> None:
        """Register a health component."""
        self._components[component.name] = component

    def update(self, name: str, status: HealthStatus, message: str = "", details: dict[str, Any] | None = None) -> None:
        """Update a component's health status."""
        if name in self._components:
            self._components[name].status = status
            self._components[name].message = message
            self._components[name].details = details or {}
            self._components[name].last_check = datetime.utcnow()
        else:
            self.register(ComponentHealth(
                name=name,
                status=status,
                message=message,
                details=details or {},
            ))

    def get_status(self) -> tuple[HealthStatus, dict[str, Any]]:
        """Get overall health status and details."""
        if not self._components:
            return HealthStatus.HEALTHY, {"message": "No components registered"}

        # Determine overall status
        overall = HealthStatus.HEALTHY
        for component in self._components.values():
            if component.status == HealthStatus.UNHEALTHY:
                overall = HealthStatus.UNHEALTHY
                break
            elif component.status == HealthStatus.DEGRADED:
                overall = HealthStatus.DEGRADED

        # Build response
        components = {}
        for name, health in self._components.items():
            components[name] = {
                "status": health.status.value,
                "message": health.message,
                "last_check": health.last_check.isoformat(),
                **health.details,
            }

        return overall, {
            "status": overall.value,
            "timestamp": datetime.utcnow().isoformat(),
            "components": components,
        }

    def is_healthy(self) -> bool:
        """Check if overall status is healthy."""
        status, _ = self.get_status()
        return status != HealthStatus.UNHEALTHY


# Global health checker instance
health_checker = HealthChecker()
