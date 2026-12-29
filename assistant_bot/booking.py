"""Client for the optional Booking Service API integration."""

import asyncio
from datetime import datetime, timezone
import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def parse_start(value: str) -> str:
    dt = datetime.fromisoformat(value.strip())
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("Timezone is required")
    return dt.astimezone(timezone.utc).isoformat()


async def create_booking(base_url: str, starts_at: str, customer_ref: str) -> int | None:
    def send():
        body = json.dumps({
            "resource": "consultation",
            "starts_at": starts_at,
            "customer_ref": customer_ref,
        }).encode()
        request = Request(base_url.rstrip("/") + "/bookings", body,
                          {"Content-Type": "application/json"}, method="POST")
        with urlopen(request, timeout=10) as response:
            return int(json.load(response)["id"])

    try:
        return await asyncio.to_thread(send)
    except HTTPError as exc:
        if exc.code == 409:
            return None
        raise
