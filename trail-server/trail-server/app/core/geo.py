import math

EARTH_RADIUS = 6371000


def distance_meters(a, b):
    lat1 = math.radians(a["lat"])
    lat2 = math.radians(b["lat"])
    dlat = lat2 - lat1
    dlon = math.radians(b["lon"] - a["lon"])
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS * math.asin(math.sqrt(h))


def to_meters(point, origin):
    x = (point["lon"] - origin["lon"]) * 111320 * math.cos(math.radians(origin["lat"]))
    y = (point["lat"] - origin["lat"]) * 110540
    return x, y


def distance_to_segment(p, a, b):
    abx, aby = b[0] - a[0], b[1] - a[1]
    apx, apy = p[0] - a[0], p[1] - a[1]
    ab2 = abx * abx + aby * aby
    if ab2 == 0:
        return math.hypot(apx, apy)
    t = (apx * abx + apy * aby) / ab2
    t = max(0.0, min(1.0, t))
    cx, cy = a[0] + t * abx, a[1] + t * aby
    return math.hypot(p[0] - cx, p[1] - cy)


if __name__ == "__main__":
    a = {"lat": 55.75, "lon": 37.61}
    b = {"lat": 55.76, "lon": 37.62}
    print("метров между точками:", distance_meters(a, b))

    p = (50.0, 30.0)
    print("расстояние до отрезка:", distance_to_segment(p, (0.0, 0.0), (100.0, 0.0)))
