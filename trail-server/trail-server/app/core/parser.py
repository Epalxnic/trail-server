import xml.etree.ElementTree as ET


def parse_gpx(file_path):
    tree = ET.parse(file_path)
    points = []
    for elem in tree.iter():
        if elem.tag.endswith("trkpt"):
            lat = float(elem.get("lat"))
            lon = float(elem.get("lon"))
            ele = None
            time_text = None
            for child in elem:
                if child.tag.endswith("ele"):
                    ele = float(child.text)
                if child.tag.endswith("time"):
                    time_text = child.text
            points.append({"lat": lat, "lon": lon, "ele": ele, "time": time_text})
    return points


if __name__ == "__main__":
    pts = parse_gpx("samples/test.gpx")
    print("точек:", len(pts))
    print("первая точка:", pts[0])
