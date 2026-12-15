from dataclasses import dataclass
from typing import Any

from infrai_client import InfraiClient


@dataclass(frozen=True)
class ShipmentEvent:
    shipment_id: str
    status: str
    recipient: str
    proof_of_delivery: str | None = None
    exception_note: str | None = None


def process_shipment(event: ShipmentEvent, client: InfraiClient) -> dict[str, Any]:
    if event.status == "delivered":
        return {"shipment_id": event.shipment_id, "state": "completed", "proof_of_delivery": event.proof_of_delivery}
    if event.status == "delayed" or event.exception_note:
        reply = client.send(
            event.recipient,
            f"Shipment {event.shipment_id} needs attention",
            event.exception_note or "The shipment needs attention.",
            f"shipment-{event.shipment_id}-exception",
        )
        return {"shipment_id": event.shipment_id, "state": "exception_notified", "message_id": reply["data"]["message_id"]}
    return {"shipment_id": event.shipment_id, "state": "in_transit"}
