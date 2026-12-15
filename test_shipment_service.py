from shipment_service import ShipmentEvent, process_shipment


class FakeClient:
    def send(self, to, subject, body, request_key):
        assert request_key == "shipment-SHP-42-exception"
        return {"ok": True, "data": {"message_id": "msg-42"}}


def test_exception_becomes_a_notification():
    event = ShipmentEvent("SHP-42", "delayed", "ops@example.com", exception_note="Road closure")
    assert process_shipment(event, FakeClient()) == {
        "shipment_id": "SHP-42", "state": "exception_notified", "message_id": "msg-42"
    }


def test_delivery_records_proof_without_email():
    event = ShipmentEvent("SHP-43", "delivered", "ops@example.com", proof_of_delivery="pod/SHP-43.pdf")
    assert process_shipment(event, FakeClient()) == {
        "shipment_id": "SHP-43", "state": "completed", "proof_of_delivery": "pod/SHP-43.pdf"
    }
