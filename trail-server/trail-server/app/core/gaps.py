from datetime import datetime

from app.core.geo import distance_meters


def parse_time(text):
    # Превращает строку времени из GPX в объект datetime
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def is_gap(prev_point, new_point, limit_seconds=120):
    # Между точками больше двух минут — был разрыв сигнала
    dt = (new_point["time"] - prev_point["time"]).total_seconds()
    return dt > limit_seconds


def gap_distance(prev_point, new_point):
    # Расстояние по прямой через "слепое" окно: минимум, который человек прошёл
    return distance_meters(prev_point, new_point)


if __name__ == "__main__":
    a = {"lat": 55.750, "lon": 37.610, "time": parse_time("2026-05-01T10:00:00Z")}
    b = {"lat": 55.751, "lon": 37.611, "time": parse_time("2026-05-01T10:01:00Z")}
    c = {"lat": 55.770, "lon": 37.630, "time": parse_time("2026-05-01T10:26:00Z")}

    print("разрыв a-b?:", is_gap(a, b))
    print("разрыв a-c?:", is_gap(a, c))
    print("метров через разрыв:", round(gap_distance(a, c), 1))
