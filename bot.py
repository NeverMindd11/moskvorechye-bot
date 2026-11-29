
import os
import json
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.parse import urlencode
from datetime import datetime

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_IDS = os.environ["TELEGRAM_CHAT_ID"].split(",")

PROJECT_ID = 1874
PARKING_TYPE = "5"

PIK_URL = "https://api.pik.ru/v2/filter?filter=1"
PROJECT_URL = "https://www.pik.ru/moskvorechye"

STATE_FILE = Path(__file__).with_name("state.json")


def get_parking_count():
    request = Request(
        PIK_URL,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urlopen(request, timeout=30) as response:
        data = json.load(response)

    for project in data["block"]:
        if project["id"] == PROJECT_ID:
            count = project["counts"][PARKING_TYPE]

            if type(count) is not int or count < 0:
                raise ValueError("Invalid parking count")

            return count

    raise RuntimeError("Project not found")


def send_message(text):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    for chat_id in CHAT_IDS:
        data = urlencode({
            "chat_id": chat_id.strip(),
            "text": text
        }).encode("utf-8")

        with urlopen(url, data=data, timeout=30) as response:
            result = json.load(response)

        if not result.get("ok"):
            raise RuntimeError("Telegram message failed")

def main():
    count = get_parking_count()

    previous = 0

    if STATE_FILE.exists():
        previous = json.loads(
            STATE_FILE.read_text(encoding="utf-8")
        )["count"]

    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}]")
    print(f"Available parking spaces: {count}")

    if count > 0 and previous == 0:
        send_message(
            "рџљЁ РџРћРЇР’РР›РРЎР¬ РњРђРЁРРќРћ-РњР•РЎРўРђ!\n\n"
            "Р–Рљ В«РњРѕСЃРєРІРѕСЂРµС‡СЊРµВ» вЂ” РџРРљ\n"
            f"Р”РѕСЃС‚СѓРїРЅРѕ РјРµСЃС‚: {count}\n\n"
            f"{PROJECT_URL}"
        )
        print("Notification sent")

    STATE_FILE.write_text(
        json.dumps({"count": count}),
        encoding="utf-8"
    )


if __name__ == "__main__":
    main()
