import os
import tempfile
import unittest
from unittest.mock import patch, Mock

from fastapi.testclient import TestClient

with patch.dict(os.environ, OPENWEATHER_API_KEY="test"):
    from main import app
from analytics import get_city_summary


class WeatherTests(unittest.TestCase):
    def test_api(self):
        with tempfile.TemporaryDirectory() as folder, patch("database.DB_NAME", folder + "/test.db"):
            with TestClient(app) as client, patch("weather_api.requests.get") as get:
                self.assertEqual(client.get("/analytics").json(), {"message": "Нет данных для анализа"})
                for city, temp, wind in [("Иркутск", -6, 8), ("Сочи", 19, 5),
                                         ("Москва", 1, 2), ("Иркутск", -4, 3)]:
                    get.return_value = Mock(status_code=200)
                    get.return_value.json.return_value = {
                        "name": city, "main": {"temp": temp},
                        "weather": [{"description": "ясно"}], "wind": {"speed": wind}}
                    self.assertEqual(client.post("/weather/" + city).status_code, 200)
                get.return_value = Mock(status_code=404)
                self.assertEqual(client.post("/weather/unknown").status_code, 404)
            with TestClient(app) as client:
                history = client.get("/history").json()["history"]
                self.assertEqual([r["id"] for r in history], [4, 3, 2, 1])
                stats = client.get("/analytics").json()
                self.assertEqual(stats["total_records"], 4)
                self.assertEqual(stats["avg_temperature"], 2.5)
                self.assertEqual(stats["most_checked_city"], "Иркутск")
                self.assertEqual(stats["hottest"]["city"], "Сочи")
                self.assertEqual(stats["coldest"]["temperature"], -6)
                self.assertEqual(stats["windiest"]["wind_speed"], 8)
                self.assertEqual(len(client.get("/analytics/windy?min_speed=5").json()), 1)
                self.assertEqual(client.get("/analytics/иркутск").json()["avg_temperature"], -5)
                self.assertEqual(client.delete("/history/ИРКУТСК").status_code, 200)
                self.assertEqual(client.get("/history").json()["total"], 2)
                self.assertEqual(client.delete("/history/Иркутск").status_code, 404)

    def test_advice(self):
        for temp, word in [(-1, "мороз"), (0, "куртку"), (15, "куртку"), (16, "налегке")]:
            result = get_city_summary([{"city": "Сочи", "temperature": temp}], "сочи")
            self.assertIn(word, result["advice"])
