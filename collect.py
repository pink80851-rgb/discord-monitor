import json
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

CONFIG = Path("servers.json")
HISTORY_DIR = Path("data/history")

HISTORY_DIR.mkdir(parents=True, exist_ok=True)

with CONFIG.open("r", encoding="utf-8") as f:
    servers = json.load(f)

for server in servers:
    if not server.get("enabled", False):
        continue

    if server.get("status") != "prelaunch":
        continue

    code = server["invite_code"]
    guild_id = str(server["guild_id"])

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

        # 確認邀請連結仍然指向原本的 Discord
        actual_guild_id = str(data["guild"]["id"])

        if actual_guild_id != guild_id:
            print(f"ERROR: {server['name']} Guild ID mismatch")
            continue

        members = data.get("approximate_member_count")
        online = data.get("approximate_presence_count")

        if not isinstance(members, int) or not isinstance(online, int):
            print(f"ERROR: {server['name']} Missing member counts")
            continue

        timestamp = datetime.now(timezone.utc).isoformat()

        record = {
            "timestamp": timestamp,
            "members": members,
            "online": online
        }

        history_file = HISTORY_DIR / f"{guild_id}.json"

        # 讀取既有歷史
        if history_file.exists():
            with history_file.open("r", encoding="utf-8") as f:
                history = json.load(f)
        else:
            history = []

        # 新增紀錄
        history.append(record)

        # 儲存 JSON
        with history_file.open("w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
            f.write("\n")

        print(json.dumps({
            "name": server["name"],
            "guild_id": guild_id,
            **record
        }, ensure_ascii=False))

    except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as e:
        print(f"ERROR: {server['name']} - {e}")
