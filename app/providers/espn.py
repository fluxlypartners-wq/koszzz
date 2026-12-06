
import httpx
from datetime import datetime
from zoneinfo import ZoneInfo


BASE_URL = (
    "https://site.api.espn.com/apis/site/v2/"
    "sports/basketball/nba/scoreboard"
)


class ESPN:
    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=20,
            headers={"Accept": "application/json"},
        )

    async def get_games(self, date=None):
        if date is None:
            date = datetime.now(
                ZoneInfo("Europe/Warsaw")
            ).strftime("%Y%m%d")
        else:
            date = date.replace("-", "")

        response = await self.client.get(
            BASE_URL,
            params={"dates": date},
        )
        response.raise_for_status()

        data = response.json()
        games = []

        for event in data.get("events", []):
            competitions = event.get("competitions", [])
            if not competitions:
                continue

            competition = competitions[0]
            home = "Unknown"
            away = "Unknown"

            for competitor in competition.get("competitors", []):
                team_name = competitor.get("team", {}).get(
                    "displayName", "Unknown"
                )

                if competitor.get("homeAway") == "home":
                    home = team_name
                elif competitor.get("homeAway") == "away":
                    away = team_name

            status = (
                event.get("status", {})
                .get("type", {})
                .get("description", "Unknown")
            )

            games.append({
                "id": event.get("id"),
                "home": home,
                "away": away,
                "tournament": "NBA",
                "status": status,
                "start": event.get("date"),
            })

        return games

    async def close(self):
        await self.client.aclose()
