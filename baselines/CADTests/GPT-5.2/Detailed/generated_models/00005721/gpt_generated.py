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
        # --- Parameters (units as provided) ---
        length = 1.5
        width = 0.73113
        depth = 0.00472
    
        # --- Step 1-2: Triangle profile (obtuse scalene), centered; one vertex upwards (+Y) ---
        # Fix bounding box:
        #   base at y = -width/2 with vertices at x = ±length/2
        #   apex at y = +width/2
        #
        # For apex angle to be obtuse:
        #   with base endpoints at ±L/2, height=h, apex x-offset=x,
        #   angle at apex is obtuse iff x^2 + h^2 < (L/2)^2.
        # Here h=width, L/2=0.75 => |x| must be < ~0.172.
        # Choose a small x-offset to keep obtuse while ensuring scalene.
        ax = 0.10  # absolute units
    
        A = (ax,  width / 2.0)                 # apex (up), slight X shift => scalene
        B = (-length / 2.0, -width / 2.0)      # left base
        C = ( length / 2.0, -width / 2.0)      # right base
    
        tri = cq.Workplane("XY").moveTo(*A).lineTo(*B).lineTo(*C).close()
    
        # --- Step 3: Extrude ---
        result = tri.extrude(depth)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - length) < TOL, f"Overall X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Overall Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Overall Z depth: expected {depth}, got {bb.zlen}"
    
        # Centering checks (bbox centered in X and Y; Z from 0..depth)
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - depth) < TOL, f"Z max: expected {depth}, got {bb.zmax}"
    
        # Face types/counts: triangular prism => 5 planar faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 5, f"Planar face count: expected 5 (triangular prism), got {plane_faces}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume = area * depth
        x1, y1 = A
        x2, y2 = B
        x3, y3 = C
        tri_area = abs(x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2)) / 2.0
        expected_vol = tri_area * depth
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(1e-9, expected_vol * 1e-4), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Orientation: max Y vertex at +width/2
        max_y = max(v.Center().y for v in result.vertices().vals())
        assert abs(max_y - (width / 2.0)) < TOL, f"Apex max Y: expected {width/2.0}, got {max_y}"
    
        # Scalene check: all side lengths different
        def dist(P, Q):
            return math.hypot(P[0] - Q[0], P[1] - Q[1])
    
        AB = dist(A, B)
        BC = dist(B, C)
        CA = dist(C, A)
        assert min(abs(AB - BC), abs(BC - CA), abs(CA - AB)) > 1e-3, (
            f"Scalene check failed: side lengths AB={AB}, BC={BC}, CA={CA}"
        )
    
        # Obtuse check: compute all interior angles and ensure max > 90°
        def angle_at(P, Q, R):
            u = (P[0] - Q[0], P[1] - Q[1])
            v = (R[0] - Q[0], R[1] - Q[1])
            dot = u[0] * v[0] + u[1] * v[1]
            nu = math.hypot(u[0], u[1])
            nv = math.hypot(v[0], v[1])
            cosang = dot / (nu * nv)
            cosang = max(-1.0, min(1.0, cosang))
            return math.degrees(math.acos(cosang))
    
        ang_A = angle_at(B, A, C)
        ang_B = angle_at(A, B, C)
        ang_C = angle_at(A, C, B)
        max_ang = max(ang_A, ang_B, ang_C)
        assert max_ang > 90.0, (
            f"Obtuse check failed: expected some angle > 90°, got angles A={ang_A:.3f}°, B={ang_B:.3f}°, C={ang_C:.3f}°"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00005721/gpt_generated.stl')
