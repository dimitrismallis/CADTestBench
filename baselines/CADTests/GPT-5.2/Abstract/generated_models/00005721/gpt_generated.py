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
        # --- Parameters ---
        # Triangle vertices in XY (mm). Chosen to be scalene and obtuse.
        A = (0.0, 0.0)
        B = (60.0, 0.0)
        C = (20.0, 25.0)
        thickness = 5.0  # extrude height in +Z
    
        # --- Step 1: Create triangle wire from three points ---
        tri = (
            cq.Workplane("XY")
            .moveTo(A[0], A[1])
            .lineTo(B[0], B[1])
            .lineTo(C[0], C[1])
            .close()
        )
    
        # --- Step 2: Make a solid by extruding the triangular face ---
        result = tri.extrude(thickness)
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Basic sanity: one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Bounding box checks (triangle spans x:[0,60], y:[0,25], z:[0,5])
        assert abs(bb.xlen - 60.0) < TOL, f"BB X length: expected 60.0, got {bb.xlen}"
        assert abs(bb.ylen - 25.0) < TOL, f"BB Y length: expected 25.0, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"BB Z length: expected {thickness}, got {bb.zlen}"
        assert abs(bb.xmin - 0.0) < TOL and abs(bb.xmax - 60.0) < TOL, (
            f"BB X extents: expected [0,60], got [{bb.xmin},{bb.xmax}]"
        )
        assert abs(bb.ymin - 0.0) < TOL and abs(bb.ymax - 25.0) < TOL, (
            f"BB Y extents: expected [0,25], got [{bb.ymin},{bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - thickness) < TOL, (
            f"BB Z extents: expected [0,{thickness}], got [{bb.zmin},{bb.zmax}]"
        )
    
        # Planar face count: for an extruded triangle prism => 5 planar faces
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 5, f"Planar faces: expected 5 (2 caps + 3 sides), got {planar_faces}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Volume check: area(triangle) * thickness
        # area = 0.5*|cross(B-A, C-A)|
        Ax, Ay = A
        Bx, By = B
        Cx, Cy = C
        area = 0.5 * abs((Bx - Ax) * (Cy - Ay) - (By - Ay) * (Cx - Ax))
        expected_vol = area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
        )
    
        # Geometry intent checks from the defining points:
        # 1) Scalene: all three side lengths different
        def dist(P, Q):
            return math.hypot(P[0] - Q[0], P[1] - Q[1])
    
        AB = dist(A, B)
        BC = dist(B, C)
        CA = dist(C, A)
    
        # Ensure pairwise differences exceed tolerance (avoid accidental equality)
        assert abs(AB - BC) > 1e-3 and abs(BC - CA) > 1e-3 and abs(CA - AB) > 1e-3, (
            f"Scalene check failed: AB={AB:.6f}, BC={BC:.6f}, CA={CA:.6f} (expected all different)"
        )
    
        # 2) Obtuse: one angle > 90°. Check angle at C using dot product of vectors CA and CB.
        v1 = (A[0] - C[0], A[1] - C[1])  # C->A
        v2 = (B[0] - C[0], B[1] - C[1])  # C->B
        dot = v1[0] * v2[0] + v1[1] * v2[1]
        assert dot < 0.0, (
            f"Obtuse check failed: dot(C->A, C->B) expected < 0 for obtuse angle at C, got {dot}"
        )
    
        # Also ensure it's a valid (non-degenerate) triangle area
        assert area > 1.0, f"Triangle area: expected > 1 mm^2 (non-degenerate), got {area}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00005721/gpt_generated.stl')
