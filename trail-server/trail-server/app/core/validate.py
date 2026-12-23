from app.core.gaps import parse_time
from app.core.geo import distance_meters


def coordinates_ok(point):
    lat = point.get("lat")
    lon = point.get("lon")
    if lat is None or lon is None:
        return False
    return -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0


def validate_route(points, max_speed=3.0, speed_tolerance=1.5):
    # Возвращает три значения: статус, причина, очищенный список точек
    if not points:
        return "error", "no_points", []

    clean = []
    for p in points:
        if coordinates_ok(p):
            clean.append(p)

    if not clean:
        return "error", "all_points_invalid", []

    # Проверяем соседние точки: реалистичная ли скорость между ними
    for i in range(len(clean) - 1):
        a, b = clean[i], clean[i + 1]
        if a.get("time") and b.get("time"):
            dt = (parse_time(b["time"]) - parse_time(a["time"])).total_seconds()
            if dt > 0:
                speed = distance_meters(a, b) / dt
                if speed > max_speed * speed_tolerance:
                    return "error", "impossible_jump", clean

    return "ok", None, clean


if __name__ == "__main__":
    from app.core.parser import parse_gpx

    good = parse_gpx("samples/test.gpx")
    status, reason, clean = validate_route(good)
    print("нормальный маршрут:", status, reason)

    status, reason, clean = validate_route([])
    print("пустой:", status, reason)

    broken = [dict(p) for p in good]
    broken[2]["lat"] = 999.0
    status, reason, clean = validate_route(broken)
    print("с битой точкой:", status, reason, "осталось точек:", len(clean))

    jump = [
        {"lat": 55.750, "lon": 37.610, "time": "2026-05-01T10:00:00Z"},
        {"lat": 55.760, "lon": 37.610, "time": "2026-05-01T10:00:10Z"},
    ]
    status, reason, clean = validate_route(jump)
    print("невозможный прыжок:", status, reason)
