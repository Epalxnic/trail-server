from app.core.geo import distance_meters
from app.core.parser import parse_gpx


def accuracy_ok(point, limit=25.0):
    acc = point.get("accuracy")
    return acc is None or acc <= limit


def window_is_noise(window, min_ratio=0.3):
    if len(window) < 2:
        return False
    path = 0.0
    for i in range(len(window) - 1):
        path += distance_meters(window[i], window[i + 1])
    if path == 0:
        return False
    displacement = distance_meters(window[0], window[-1])
    return displacement / path < min_ratio


if __name__ == "__main__":
    walk = parse_gpx("samples/test.gpx")
    noise = parse_gpx("samples/noise.gpx")
    print("идущий маршрут — это шум?:", window_is_noise(walk))
    print("стояние с джиттером — это шум?:", window_is_noise(noise))
