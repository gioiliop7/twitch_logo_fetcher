from fastapi import FastAPI
import httpx
import os

app = FastAPI()

TWITCH_CLIENT_ID = os.getenv("TWITCH_CLIENT_ID")
TWITCH_CLIENT_SECRET = os.getenv("TWITCH_CLIENT_SECRET")

cached_token = None
token_expires = 0


async def get_app_token():
    import time
    global cached_token, token_expires

    if cached_token and token_expires > time.time():
        return cached_token

    async with httpx.AsyncClient() as client:
        res = await client.post(
            "https://id.twitch.tv/oauth2/token",
            params={
                "client_id": TWITCH_CLIENT_ID,
                "client_secret": TWITCH_CLIENT_SECRET,
                "grant_type": "client_credentials",
            },
        )
        data = res.json()
        cached_token = data["access_token"]
        token_expires = time.time() + data["expires_in"] - 30
        return cached_token


@app.get("/logo")
async def get_logo(login: str):
    token = await get_app_token()

    async with httpx.AsyncClient() as client:
        res = await client.get(
            "https://api.twitch.tv/helix/users",
            params={"login": login},
            headers={
                "Client-ID": TWITCH_CLIENT_ID,
                "Authorization": f"Bearer {token}",
            },
        )
        data = res.json()

    if not data.get("data"):
        return {"logo": None}

    return {"logo": data["data"][0]["profile_image_url"]}
