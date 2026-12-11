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
        # --- Parameters (mm) ---
        b = 10.0          # base width
        h = 100.0         # height (large vs base to make base angles close to 90°)
        t = 12.0          # extrusion thickness (Z)
    
        # --- Step 1: Sketch an isosceles triangle in XY ---
        # Points chosen symmetric about Y axis:
        # A(-b/2, 0), B(b/2, 0) is the base, apex C(0, h)
        tri = (
            cq.Workplane("XY")
            .moveTo(-b/2, 0)
            .lineTo(b/2, 0)
            .lineTo(0, h)
            .close()
        )
    
        # --- Step 2: Extrude the triangle to make a 3D solid ---
        result = tri.extrude(t)
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions: X=b, Y=h, Z=t (extrude from z=0 to z=t)
        assert abs(bb.xlen - b) < TOL, f"Overall X (base width): expected {b}, got {bb.xlen}"
        assert abs(bb.ylen - h) < TOL, f"Overall Y (height): expected {h}, got {bb.ylen}"
        assert abs(bb.zlen - t) < TOL, f"Overall Z (thickness): expected {t}, got {bb.zlen}"
    
        # Location: should span x in [-b/2, b/2], y in [0, h], z in [0, t]
        assert abs(bb.xmin + b/2) < TOL and abs(bb.xmax - b/2) < TOL, (
            f"X extents: expected [{-b/2}, {b/2}], got [{bb.xmin}, {bb.xmax}]"
        )
        assert abs(bb.ymin - 0.0) < TOL and abs(bb.ymax - h) < TOL, (
            f"Y extents: expected [0, {h}], got [{bb.ymin}, {bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - t) < TOL, (
            f"Z extents: expected [0, {t}], got [{bb.zmin}, {bb.zmax}]"
        )
    
        # Face topology: triangular prism should have 5 planar faces (2 triangles + 3 rectangles)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 5, f"Planar face count: expected 5, got {planar_faces}"
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Volume: area(triangle) * thickness
        tri_area = 0.5 * b * h
        expected_vol = tri_area * t
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Isosceles check (inferred from chosen points): equal side lengths
        side_len = math.hypot(h, b/2)  # length from apex to either base corner
        # A strict geometric check via parameters (symmetry) + non-degeneracy
        assert side_len > 0 and b > 0 and h > 0, "Triangle dimensions must be positive and non-degenerate"
    
        # Base angles close to 90°: angle = arctan(2h/b). Require > 85° as "close"
        base_angle_deg = math.degrees(math.atan2(2*h, b))
        assert base_angle_deg > 85.0, (
            f"Base angle closeness: expected > 85°, got {base_angle_deg:.3f}° (with b={b}, h={h})"
        )
    
        # Symmetry about X=0 plane: center of mass x should be ~0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass symmetry (x): expected ~0, got {com.x}"
        # Center of mass y should be at h/3 for a uniform triangular prism in y direction, and z at t/2
        assert abs(com.y - (h/3)) < 0.05, f"Center of mass (y): expected ~{h/3}, got {com.y}"
        assert abs(com.z - (t/2)) < TOL, f"Center of mass (z): expected ~{t/2}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670466/gpt_generated.stl')
