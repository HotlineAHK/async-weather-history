from collections import Counter


def calculate_general_stats(records):
    if not records:
        return {"message": "Нет данных для анализа"}
    hottest = max(records, key=lambda r: r["temperature"])
    coldest = min(records, key=lambda r: r["temperature"])
    windiest = max(records, key=lambda r: r["wind_speed"])
    counts = Counter(r["city"].casefold() for r in records)
    top = counts.most_common(1)[0][0]
    return {
        "total_records": len(records),
        "avg_temperature": round(sum(r["temperature"] for r in records) / len(records), 1),
        "hottest": {"city": hottest["city"], "temperature": hottest["temperature"]},
        "coldest": {"city": coldest["city"], "temperature": coldest["temperature"]},
        "windiest": {"city": windiest["city"], "wind_speed": windiest["wind_speed"]},
        "most_checked_city": next(r["city"] for r in records if r["city"].casefold() == top),
    }


def get_city_summary(records, city):
    temps = [r["temperature"] for r in records if r["city"].casefold() == city.casefold()]
    if not temps:
        return {"message": f"Нет данных по городу {city}"}
    avg = sum(temps) / len(temps)
    if avg < 0:
        advice = "Одевайтесь тепло, на улице мороз!"
    elif avg <= 15:
        advice = "Прохладно, лучше взять куртку."
    else:
        advice = "Тепло, можно идти налегке."
    return {"city": city, "checks": len(temps), "avg_temperature": round(avg, 1),
            "min_temperature": min(temps), "max_temperature": max(temps), "advice": advice}


def windy(records, min_speed):
    return [r for r in records if r["wind_speed"] > min_speed]
