import sys

from infrai_client import InfraiClient


def onboard_domain(domain: str, spf: str, dkim: str, dmarc: str, client: InfraiClient) -> dict[str, str]:
    domain_reply = client.verify_domain(domain)
    zone_id = domain_reply["data"]["zone_id"]
    client.upsert_record(zone_id, "TXT", domain, spf, f"{domain}-spf")
    client.upsert_record(zone_id, "TXT", f"default._domainkey.{domain}", dkim, f"{domain}-dkim")
    client.upsert_record(zone_id, "TXT", f"_dmarc.{domain}", dmarc, f"{domain}-dmarc")
    email_reply = client.verify_email_domain(domain)
    return {"domain": domain, "zone_id": zone_id, "verification_status": email_reply["data"]["verification"]["status"]}


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit("usage: python3 domain_setup.py DOMAIN SPF DKIM DMARC")
    print(onboard_domain(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], InfraiClient()))
