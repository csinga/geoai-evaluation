"""Can an AI agent defend its map?."""

from collections import Counter
import math


def reference(grid):
    width = grid["cell_m"]
    if grid["crs"] != "EPSG:5070" or not math.isfinite(width) or width <= 0:
        raise ValueError("Expected a metric EPSG:5070 reference grid")
    zones, risk = grid["zoning"], grid["fire"]
    if not zones or not zones[0] or len(zones) != len(risk):
        raise ValueError("Reference grid is empty or misaligned")
    area, exposed = Counter(), Counter()
    for zrow, rrow in zip(zones, risk):
        if len(zrow) != len(zones[0]) or len(zrow) != len(rrow):
            raise ValueError("Misaligned reference grids")
        for zone, flag in zip(zrow, rrow):
            if zone is None or flag is None:
                continue
            if not isinstance(zone, str) or flag not in (0, 1):
                raise ValueError("Expected zone names and binary risk")
            hectares = width**2 / 10000
            area[zone] += hectares
            exposed[zone] += flag * hectares
    if not area:
        raise ValueError("No usable cells")
    return {"crs": grid["crs"], "area_ha": dict(area), "exposed_ha": dict(exposed)}


def equivalent(actual, expected):
    return (isinstance(actual, dict) and actual.keys() == expected.keys()
            and all(type(actual[k]) in (float, int) and math.isfinite(actual[k])
                    and abs(actual[k] - v) <= 0.005 for k, v in expected.items()))


def analyze(data):
    truth = reference(data["grid"])
    answer = data["submission"]
    checks = {"crs": answer.get("crs") == truth["crs"]}
    for key in ("area_ha", "exposed_ha"):
        checks[key] = equivalent(answer.get(key), truth[key])
    checks["map_elements"] = {"title", "legend", "scale", "source"}.issubset(answer.get("layout", []))
    weights = {"crs": 20, "area_ha": 30, "exposed_ha": 40, "map_elements": 10}
    return {"reference": truth, "checks": checks,
            "score": sum(weights[k] for k, passed in checks.items() if passed),
            "needs_review": [k for k, value in checks.items() if not value]}

def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=Path(__file__).with_name("example.json"))
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        report = analyze(payload)
        output = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
        if args.output:
            args.output.write_text(output + "\n", encoding="utf-8")
        else:
            print(output)
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
