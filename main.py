"""
IP Geolocation Microservice

A microservice built with cloops.microservices SDK that provides
geographic information for IP addresses.
"""

import re
import httpx
import asyncio
from cloops.microservices import Microservice


def validate_ip(ip: str) -> bool:
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if not re.match(pattern, ip):
        return False
    return all(0 <= int(p) <= 255 for p in ip.split("."))


async def get_geolocation(ip: str):
    url = f"http://ip-api.com/json/{ip}"

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url)
        response.raise_for_status()
        data = response.json()

        if data.get("status") != "success":
            raise Exception(data.get("message", "API failure"))

        return {
            "ip": data["query"],
            "country": data["country"],
            "city": data["city"],
            "latitude": data["lat"],
            "longitude": data["lon"]
        }


service = Microservice(name="ip-geo-service")


@service.handler("ip.geolocation")
async def handle_ip_geolocation(msg):
    ip = msg.get("ip")

    if not ip:
        return {"error": "IP address is required"}

    if not isinstance(ip, str):
        return {"error": "IP address must be a string"}

    if not validate_ip(ip):
        return {"error": "Invalid IP address format"}

    try:
        return await get_geolocation(ip)
    except Exception as e:
        return {"error": str(e)}


if __name__ == "__main__":
    import asyncio
    asyncio.run(service.start())

