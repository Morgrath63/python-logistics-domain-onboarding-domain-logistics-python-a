import os

from infrai_client import InfraiClient
from shipment_service import ShipmentEvent, process_shipment


recipient = os.environ.get("DEMO_EMAIL_TO")
if not recipient:
    raise SystemExit("DEMO_EMAIL_TO is required")

event = ShipmentEvent("SHP-42", "delayed", recipient, exception_note="The delivery window moved by one day.")
print(process_shipment(event, InfraiClient()))
