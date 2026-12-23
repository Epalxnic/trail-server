from app.core.geo import distance_meters
from app.core.parser import parse_gpx


def total_distance(points):
    total = 0.0
    for i in range(len(points) - 1):
        total += distance_meters(points[i], points[i + 1])
    return total


def elevation_gain(points, ignore=1.0):
    gain = 0.0
    for i in range(len(points) - 1):
        e1 = points[i]["ele"]
        e2 = points[i + 1]["ele"]
        if e1 is not None and e2 is not None:
            diff = e2 - e1
            if diff > ignore:
                gain += diff
    return gain


def estimate_hours(distance_m, gain_m):
    return distance_m / 1000 / 5 + gain_m / 600


if __name__ == "__main__":
    pts = parse_gpx("samples/test.gpx")
    dist = total_distance(pts)
    gain = elevation_gain(pts)
    hours = estimate_hours(dist, gain)
    print("дистанция (м):", round(dist, 1))
    print("набор высоты (м):", gain)
    print("примерное время (мин):", round(hours * 60, 1))
