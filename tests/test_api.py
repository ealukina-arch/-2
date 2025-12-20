import asyncio

import httpx
from app.main import app


async def _post_json(client: httpx.AsyncClient, url: str, data: dict) -> httpx.Response:
    return await client.post(url, json=data)


async def _get(client: httpx.AsyncClient, url: str) -> httpx.Response:
    return await client.get(url)


async def _patch_json(client: httpx.AsyncClient, url: str, data: dict) -> httpx.Response:
    return await client.patch(url, json=data)


def test_submit_and_get_pass():
    transport = httpx.ASGITransport(app=app)
    async def run():
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            payload = {
                "beauty_title": "пер.",
                "title": "Тестовый перевал",
                "other_titles": "",
                "connect": "",
                "add_time": None,
                "user": {
                    "email": "test@example.com",
                    "fam": "Иванов",
                    "name": "Иван",
                    "otc": "Иванович",
                    "phone": "+79990000000",
                },
                "coords": {
                    "latitude": 55.0,
                    "longitude": 37.0,
                    "height": 1000,
                },
                "difficulty": {
                    "winter": "1A",
                    "spring": None,
                    "summer": "1A",
                    "autumn": None,
                },
                "images": [
                    {"image_url": "http://example.com/1.jpg"},
                    {"image_url": "http://example.com/2.jpg"},
                ],
            }

            r = await _post_json(client, "/submitData", payload)
            assert r.status_code == 200
            data = r.json()
            assert data["status"] == 1
            assert data["id"] is not None
            pid = data["id"]

            r2 = await _get(client, f"/submitData/{pid}")
            assert r2.status_code == 200
            d2 = r2.json()
            assert d2["title"] == payload["title"]
            assert d2["status"] == "new"

    asyncio.run(run())


def test_patch_pass():
    transport = httpx.ASGITransport(app=app)
    async def run():
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            payload = {
                "beauty_title": "пер.",
                "title": "Перевал для PATCH",
                "other_titles": "",
                "connect": "",
                "add_time": None,
                "user": {
                    "email": "patch@example.com",
                    "fam": "Петров",
                    "name": "Петр",
                    "otc": "Петрович",
                    "phone": "+79991111111",
                },
                "coords": {
                    "latitude": 50.0,
                    "longitude": 40.0,
                    "height": 1200,
                },
                "difficulty": {
                    "winter": "1A",
                    "spring": "1A",
                    "summer": "1A",
                    "autumn": "1A",
                },
                "images": [],
            }

            r = await _post_json(client, "/submitData", payload)
            assert r.status_code == 200
            pid = r.json()["id"]

            patch_payload = {
                "title": "Новое название",
                "coords": {
                    "latitude": 51.0,
                    "longitude": 41.0,
                    "height": 1300,
                },
            }

            r2 = await _patch_json(client, f"/submitData/{pid}", patch_payload)
            assert r2.status_code == 200
            d2 = r2.json()
            assert d2["state"] == 1

            r3 = await _get(client, f"/submitData/{pid}")
            assert r3.status_code == 200
            d3 = r3.json()
            assert d3["title"] == "Новое название"
            assert d3["coords"][0]["height"] == 1300

    asyncio.run(run())
