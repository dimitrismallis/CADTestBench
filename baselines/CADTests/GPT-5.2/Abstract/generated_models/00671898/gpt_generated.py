import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (all mm) ---
        depth = 20.0
    
        # Baseline endpoints for the 3 connected triangles (profile in XY)
        x0 = 0.0
        x1 = 30.0
        x2 = 70.0
        x3 = 100.0
    
        # Center triangle: equilateral with base from x1 to x2
        base_c = x2 - x1  # 40
        h_eq = (math.sqrt(3) / 2.0) * base_c  # ~34.641
        apex_c = ((x1 + x2) / 2.0, h_eq)  # (50, h_eq)
    
        # Left triangle: acute scalene with base x0-x1
        # Choose an apex with x between endpoints, height less than base to keep acute.
        apex_l = (12.0, 22.0)
    
        # Right triangle: acute scalene with base x2-x3
        apex_r = (88.0, 18.0)
    
        # --- Step 1: Create the "three mountains" 2D profile as a single closed wire ---
        # Outline goes: left base start -> left apex -> shared base between triangles -> center apex
        # -> shared base -> right apex -> right base end -> back along baseline to start.
        pts = [
            (x0, 0.0),
            apex_l,
            (x1, 0.0),
            apex_c,
            (x2, 0.0),
            apex_r,
            (x3, 0.0),
            (x0, 0.0)
        ]
    
        profile = cq.Workplane("XY").polyline(pts).close()
    
        # --- Step 2: Extrude profile to create 3D solid ---
        result = profile.extrude(depth)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall dimensions
        exp_x = x3 - x0
        exp_y = max(apex_l[1], apex_c[1], apex_r[1]) - 0.0
        exp_z = depth
    
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z length: expected {exp_z}, got {bb.zlen}"
        assert abs(bb.xmin - x0) < TOL and abs(bb.xmax - x3) < TOL, (
            f"X extents: expected xmin={x0}, xmax={x3}; got xmin={bb.xmin}, xmax={bb.xmax}"
        )
        assert abs(bb.ymin - 0.0) < TOL, f"Y min: expected 0, got {bb.ymin}"
    
        # Volume check: volume = (2D polygon area) * depth
        def poly_area(points):
            # points: list of (x,y) without repeating last point; will close implicitly
            area = 0.0
            n = len(points)
            for i in range(n):
                x_i, y_i = points[i]
                x_j, y_j = points[(i + 1) % n]
                area += x_i * y_j - x_j * y_i
            return abs(area) * 0.5
    
        area2d = poly_area(pts[:-1])  # exclude repeated last point
        exp_vol = area2d * depth
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) / exp_vol < 1e-3, (
            f"Volume: expected {exp_vol:.3f}, got {got_vol:.3f}"
        )
    
        # Topology checks for an extruded simple polygon:
        # - exactly 2 planar faces parallel to XY (top and bottom)
        assert result.faces("|Z").size() == 2, (
            f"Faces parallel to XY (|Z): expected 2 (top/bottom), got {result.faces('|Z').size()}"
        )
        # - all faces should be planar (extrude of a polygon creates only planar faces)
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"All faces planar: expected {result.faces().size()}, got {result.faces('%Plane').size()}"
        )
        # - number of side faces equals number of edges in the profile (7 segments)
        # Our polyline has 7 segments (including the long baseline closing edge).
        exp_faces_total = 2 + 7
        assert result.faces().size() == exp_faces_total, (
            f"Total face count: expected {exp_faces_total}, got {result.faces().size()}"
        )
    
        # Center triangle equilateral check: verify the apex location gives equal side lengths
        def dist(p, q):
            return math.hypot(p[0] - q[0], p[1] - q[1])
    
        s1 = dist(apex_c, (x1, 0.0))
        s2 = dist(apex_c, (x2, 0.0))
        s3 = dist((x1, 0.0), (x2, 0.0))
        assert abs(s1 - s3) < 1e-6 and abs(s2 - s3) < 1e-6, (
            f"Center triangle equilateral: expected side lengths equal; got s1={s1}, s2={s2}, base={s3}"
        )
    
        # Ensure the left and right triangles are acute (all angles < 90) by dot products on 2D vectors
        def is_acute_triangle(a, b, c):
            # vertices a,b,c in 2D; check all angles acute by verifying (u·v)>0 at each vertex
            ax, ay = a; bx, by = b; cx, cy = c
            # angle at A between AB and AC
            AB = (bx-ax, by-ay); AC = (cx-ax, cy-ay)
            BA = (ax-bx, ay-by); BC = (cx-bx, cy-by)
            CA = (ax-cx, ay-cy); CB = (bx-cx, by-cy)
            def dot(u,v): return u[0]*v[0] + u[1]*v[1]
            return (dot(AB, AC) > 0) and (dot(BA, BC) > 0) and (dot(CA, CB) > 0)
    
        assert is_acute_triangle((x0,0.0), (x1,0.0), apex_l), (
            f"Left triangle acute check failed for points {(x0,0.0)}, {(x1,0.0)}, {apex_l}"
        )
        assert is_acute_triangle((x2,0.0), (x3,0.0), apex_r), (
            f"Right triangle acute check failed for points {(x2,0.0)}, {(x3,0.0)}, {apex_r}"
        )
        # Scalene check: ensure all three side lengths are distinct (within tolerance)
        l_sides = sorted([dist(apex_l,(x0,0.0)), dist(apex_l,(x1,0.0)), dist((x0,0.0),(x1,0.0))])
        r_sides = sorted([dist(apex_r,(x2,0.0)), dist(apex_r,(x3,0.0)), dist((x2,0.0),(x3,0.0))])
        assert (abs(l_sides[0]-l_sides[1]) > 1e-3 and abs(l_sides[1]-l_sides[2]) > 1e-3), (
            f"Left triangle scalene: expected distinct sides, got {l_sides}"
        )
        assert (abs(r_sides[0]-r_sides[1]) > 1e-3 and abs(r_sides[1]-r_sides[2]) > 1e-3), (
            f"Right triangle scalene: expected distinct sides, got {r_sides}"
        )
    
        # Center of bounding box should be centered in X and Z, but Y center depends on peaks; verify X center.
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x - (x0 + x3) / 2.0) < TOL, (
            f"Bounding box center X: expected {(x0+x3)/2.0}, got {cbb.x}"
        )
        assert abs(cbb.z - depth / 2.0) < TOL, f"Bounding box center Z: expected {depth/2.0}, got {cbb.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00671898/gpt_generated.stl')
