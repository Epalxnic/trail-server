from app.core.geo import to_meters, distance_to_segment
from app.core.parser import parse_gpx


def min_distance_to_route(user, route):
    # Расстояние от пользователя до ближайшего ОТРЕЗКА маршрута
    p = (0.0, 0.0)   # пользователь становится началом локальных координат
    best = None
    for i in range(len(route) - 1):
        a = to_meters(route[i], user)
        b = to_meters(route[i + 1], user)
        d = distance_to_segment(p, a, b)
        if best is None or d < best:
            best = d
    return best


def is_off_route(user, route, limit=30.0):
    # Дальше 30 метров от линии тропы — сход с маршрута
    return min_distance_to_route(user, route) > limit


if __name__ == "__main__":
    route = parse_gpx("samples/test.gpx")

    on_track = {"lat": 55.752, "lon": 37.612}    # стоит прямо на точке маршрута
    near = {"lat": 55.752, "lon": 37.6124}       # около 22 м сбоку: ещё норма
    far = {"lat": 55.752, "lon": 37.617}         # около 270 м сбоку: сошёл

    print("на маршруте, метров до тропы:", round(min_distance_to_route(on_track, route), 1))
    print("рядом, метров до тропы:", round(min_distance_to_route(near, route), 1))
    print("далеко, метров до тропы:", round(min_distance_to_route(far, route), 1))
    print("сошёл с маршрута (далеко)?:", is_off_route(far, route))
    print("сошёл с маршрута (рядом)?:", is_off_route(near, route))
