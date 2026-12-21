import json
import urllib.request
from datetime import datetime, timezone

with open("servers.json", "r", encoding="utf-8") as f:
    servers = json.load(f)

for server in servers:
    if not server.get("enabled", False):
        continue

    code = server["invite_code"]

    url = (
        f"https://discord.com/api/v10/invites/"
        f"{code}?with_counts=true"
    )

    req = urllib.request.Request(
        url,
        headers={"User-Agent": "DiscordMonitor/1.0"}
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.load(response)

        result = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "name": server["name"],
            "guild_id": data["guild"]["id"],
            "members": data.get("approximate_member_count"),
            "online": data.get("approximate_presence_count")
        }

        print(json.dumps(result, ensure_ascii=False))

    except Exception as e:
        print(f"ERROR: {server['name']} - {e}")
