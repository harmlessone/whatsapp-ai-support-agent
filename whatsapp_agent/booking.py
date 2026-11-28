from __future__ import annotations

from dataclasses import dataclass, field

from .models import AppointmentRequest


class BookingGateway:
    def request(self, appointment: AppointmentRequest) -> str:
        raise NotImplementedError


@dataclass(slots=True)
class InMemoryBookingGateway(BookingGateway):
    requests: list[AppointmentRequest] = field(default_factory=list)

    def request(self, appointment: AppointmentRequest) -> str:
        self.requests.append(appointment)
        return f"REQ-{len(self.requests):04d}"
