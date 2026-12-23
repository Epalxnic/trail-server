from app.core.parser import parse_gpx
from app.core.validate import validate_route
from app.core.gaps import is_gap, gap_distance, parse_time
from app.core.stats import estimate_hours
from app.core.geo import distance_meters


def process_route(file_path):
    points = parse_gpx(file_path)
    status, reason, clean = validate_route(points)
    if status != "ok":
        # Случай 2: маршрут непригоден. Причина наружу, статистики нет.
        return {"status": status, "reason": reason, "points": [], "stats": None, "gaps": []}

    gaps = []
    distance = 0.0
    gain = 0.0
    for i in range(len(clean) - 1):
        a, b = clean[i], clean[i + 1]
        if a.get("time") and b.get("time") and is_gap(a, b):
            # Случай 3: слепое окно. Прямая в дистанцию, высота не считается.
            gaps.append({
                "from_index": i,
                "to_index": i + 1,
                "distance_m": round(gap_distance(a, b), 1),
                "seconds": (parse_time(b["time"]) - parse_time(a["time"])).total_seconds(),
            })
            distance += gap_distance(a, b)
        else:
            distance += distance_meters(a, b)
            e1, e2 = a.get("ele"), b.get("ele")
            if e1 is not None and e2 is not None and e2 - e1 > 1.0:
                gain += e2 - e1

    hours = estimate_hours(distance, gain)
    return {
        "status": "ok",
        "reason": None,
        "points": clean,
        "gaps": gaps,
        "stats": {
            "distance_m": round(distance, 1),
            "elevation_gain_m": round(gain, 1),
            "estimated_hours": round(hours, 2),
        },
    }


if __name__ == "__main__":
    for path in ("samples/test.gpx", "samples/tunnel.gpx"):
        result = process_route(path)
        print(path)
        print("  статус:", result["status"], "точек:", len(result["points"]), "разрывов:", len(result["gaps"]))
        print("  статистика:", result["stats"])
