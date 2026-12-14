import json
import math
import sys

def get_hexagon_vertices(cx, cy, side):
  vertices = []
  for i in range(6):
    angle_deg = 60 * i - 30
    angle_rad = math.radians(angle_deg)
    x = cx + side * math.cos(angle_rad)
    y = cy + side * math.sin(angle_rad)
    vertices.append((x, y))
  return vertices


def point_in_rectangle(p_x, p_y, rectangle):
    x, y, w, h = rectangle
    res = x <= p_x <= x + w and y <= p_y <= y + h
    return res

def segments_intersect(p1, p2, q1, q2):
    def ccw(a, b, c):
        return (c[1] - a[1]) * (b[0] - a[0]) > (b[1] - a[1]) * (c[0] - a[0])
    return (ccw(p1, q1, q2) != ccw(p2, q1, q2)) and (ccw(p1, p2, q1) != ccw(p1, p2, q2))

def hex_intersects_rectangle(cx, cy, side, rectangle):
    x, y, w, h = rectangle
    hex_w = math.sqrt(3) * side
    if (cx + hex_w / 2 < x or cx - hex_w / 2 > x + w or
        cy + side < y or cy - side > y + h):
        return False

    verts = get_hexagon_vertices(cx, cy, side)
    if point_in_rectangle(cx, cy, rectangle) or any(point_in_rectangle(vx, vy, rectangle) for vx, vy in verts):
        return True

    # Check if any rectangleangle corner is inside the hexagon
    area = (math.sqrt(3) / 2) * side
    for corner_x in (x, x + w):
        for corner_y in (y, y + h):
            dx, dy = abs(corner_x - cx), abs(corner_y - cy)
            if dx <= area and dy <= side and (area * side - area * dy - 0.5 * side * dx >= 0):
                return True

    # Check if any hexagon edge crosses any rectangle edge
    rectangle_edges = [
        ((x, y), (x + w, y)),
        ((x + w, y), (x + w, y + h)),
        ((x + w, y + h), (x, y + h)),
        ((x, y + h), (x, y)),
    ]
    for i in range(6):
        h_edge = (verts[i], verts[(i + 1) % 6])
        for r_edge in rectangle_edges:
            if segments_intersect(h_edge[0], h_edge[1], r_edge[0], r_edge[1]):
                return True
    return False

def place_hexagons_for_case(case):
    a = case["side"]
    e = case.get("stage_error", 0.0)
    care_areas = case["care_areas"]

    if not care_areas:
        return []

    a_eff = a - e
    dx = math.sqrt(3) * a_eff
    dy = 1.5 * a_eff
    hex_half_w = dx / 2.0
    ox, oy = care_areas[0][0], care_areas[0][1]
    seen_cells = set()
    valid_shots = []

    for rectangle in care_areas:
        x, y, w, h = rectangle
        r_min = math.floor((y - a_eff - oy) / dy)
        r_max = math.ceil((y + h + a_eff - oy) / dy)

        for r in range(r_min, r_max + 1):
            x_offset = (dx / 2.0) if (r % 2 != 0) else 0.0
            c_min = math.floor((x - hex_half_w - ox - x_offset) / dx)
            c_max = math.ceil((x + w + hex_half_w - ox - x_offset) / dx)

            for c in range(c_min, c_max + 1):
                if (r, c) in seen_cells:
                    continue
                cx = ox + c * dx + x_offset
                cy = oy + r * dy
                if hex_intersects_rectangle(cx, cy, a_eff, rectangle):
                    seen_cells.add((r, c))
                    valid_shots.append([round(cx, 6), round(cy, 6)])

    return valid_shots[:20000]


def process_files(input_path, output_path):
    with open(input_path, "r", encoding="utf-8") as infile:
        cases = json.load(infile)

    output = [place_hexagons_for_case(case) for case in cases]

    with open(output_path, "w", encoding="utf-8") as outfile:
        json.dump(output, outfile, indent=2)

if __name__ == "__main__":
    in_file = sys.argv[1] if len(sys.argv) > 1 else "Milestone1_input.json"
    out_file = sys.argv[2] if len(sys.argv) > 2 else "output.json"
    
    process_files(in_file, out_file)
    print(f"Processed '{in_file}' -> '{out_file}'")

