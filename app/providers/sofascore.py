
import httpx
from datetime import datetime
from zoneinfo import ZoneInfo

BASE_URL = "https://www.sofascore.com/api/v1"
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
    "Referer": "https://www.sofascore.com/",
}


class SofaScore:
    def __init__(self):
        self.client = httpx.AsyncClient(
            headers=HEADERS,
            timeout=20,
            follow_redirects=True
        )

    async def get_games(self, date=None):
        if date is None:
            date = datetime.now(
                ZoneInfo("Europe/Warsaw")
            ).strftime("%Y-%m-%d")

        url = f"{BASE_URL}/sport/basketball/scheduled-events/{date}"

        response = await self.client.get(url)
        response.raise_for_status()

        data = response.json()
        games = []

        for event in data.get("events", []):
            home = event.get("homeTeam", {})
            away = event.get("awayTeam", {})

            games.append({
                "id": event.get("id"),
                "home": home.get("name", "Unknown"),
                "away": away.get("name", "Unknown"),
                "tournament": (
                    event.get("tournament", {}).get("name", "Unknown")
                ),
                "status": (
                    event.get("status", {}).get("description", "Unknown")
                ),
                "start": event.get("startTimestamp"),
            })

        return games

    async def get_lineups(self, event_id):
        url = f"{BASE_URL}/event/{event_id}/lineups"
        response = await self.client.get(url)
        response.raise_for_status()
        return response.json()

    async def close(self):
        await self.client.aclose()
