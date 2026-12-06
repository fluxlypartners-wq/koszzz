
import httpx
from datetime import datetime
from zoneinfo import ZoneInfo

BASE_URL = "https://www.sofascore.com/api/v1"

HEADERS = {
    "User-Agent": "BasketballInjuryBot/1.0",
    "Accept": "application/json",
}


class SofaScoreError(Exception):
    """Base error for SofaScore provider."""


class SofaScoreUnavailable(SofaScoreError):
    """SofaScore blocked the request or is unavailable."""


class SofaScore:
    def __init__(self):
        self.client = httpx.AsyncClient(
            headers=HEADERS,
            timeout=20,
            follow_redirects=True,
        )

    async def _get_json(self, url):
        try:
            response = await self.client.get(url)

            if response.status_code == 403:
                raise SofaScoreUnavailable(
                    "SofaScore returned 403 Forbidden. "
                    "This source is currently unavailable from this server."
                )

            response.raise_for_status()
            return response.json()

        except SofaScoreUnavailable:
            raise

        except httpx.HTTPStatusError as exc:
            raise SofaScoreUnavailable(
                f"SofaScore HTTP error: {exc.response.status_code}"
            ) from exc

        except httpx.RequestError as exc:
            raise SofaScoreUnavailable(
                f"SofaScore connection error: {exc}"
            ) from exc

    async def get_games(self, date=None):
        if date is None:
            date = datetime.now(
                ZoneInfo("Europe/Warsaw")
            ).strftime("%Y-%m-%d")

        url = f"{BASE_URL}/sport/basketball/scheduled-events/{date}"
        data = await self._get_json(url)

        games = []

        for event in data.get("events", []):
            home = event.get("homeTeam") or {}
            away = event.get("awayTeam") or {}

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
        return await self._get_json(url)

    async def close(self):
        await self.client.aclose()
