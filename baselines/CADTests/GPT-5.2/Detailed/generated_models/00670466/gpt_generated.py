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
        # --- Parameters (units as given by prompt) ---
        base = 0.150756
        tri_h = 1.5
        extr_h = 0.188445
    
        # Isosceles triangle:
        # Place base on X axis, centered at origin:
        # A(-base/2, 0), B(+base/2, 0), C(0, tri_h)
        ax, ay = -base / 2.0, 0.0
        bx, by =  base / 2.0, 0.0
        cx, cy =  0.0, tri_h
    
        # --- Step 1: Sketch triangular profile (closed wire) on XY ---
        # Use a polyline and close to guarantee a single triangular wire.
        profile = (
            cq.Workplane("XY")
            .moveTo(ax, ay)
            .lineTo(bx, by)
            .lineTo(cx, cy)
            .close()
        )
    
        # --- Step 2: Extrude to create the 3D triangular prism ---
        result = profile.extrude(extr_h)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - base) < TOL, f"Overall X length: expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - tri_h) < TOL, f"Overall Y length: expected {tri_h}, got {bb.ylen}"
        assert abs(bb.zlen - extr_h) < TOL, f"Overall Z length: expected {extr_h}, got {bb.zlen}"
    
        # Position checks (centered in X, from y=0..tri_h, z=0..extr_h)
        assert abs((bb.xmin + bb.xmax) / 2.0 - 0.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs(bb.ymin - 0.0) < TOL, f"Y min: expected 0, got {bb.ymin}"
        assert abs(bb.ymax - tri_h) < TOL, f"Y max: expected {tri_h}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - extr_h) < TOL, f"Z max: expected {extr_h}, got {bb.zmax}"
    
        # Solid / face type checks
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        # Triangular prism should have 5 planar faces (2 triangles + 3 rectangles)
        assert result.faces().size() == 5, f"Faces: expected 5, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 5, f"Planar faces: expected 5, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check: (1/2 * base * height) * extrusion
        expected_area = 0.5 * base * tri_h
        expected_vol = expected_area * extr_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(1e-6, expected_vol * 1e-4), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Vertex checks: ensure the 6 prism vertices exist at the two Z levels
        # We test isInside slightly offset in +Z/-Z around expected vertices to avoid boundary ambiguity.
        eps = 1e-6
        pts = [
            (ax, ay, extr_h * 0.5),
            (bx, by, extr_h * 0.5),
            (cx, cy, extr_h * 0.5),
        ]
        for (x, y, z) in pts:
            assert solid.isInside((x, y, z), tolerance=1e-7), (
                f"Containment: expected point inside prism near triangle region at {(x, y, z)}"
            )
    
        # Check all three triangle corners appear on the bottom face (z=0) as vertices by using bbox corners & proximity:
        # We can deterministically check the model has 6 vertices total.
        assert result.vertices().size() == 6, f"Vertices: expected 6, got {result.vertices().size()}"
    
        # Base angles near 90 degrees (geometric sanity): compute angle at A and B
        # Angle at A between vectors AB and AC; similarly at B.
        AB = np.array([bx-ax, by-ay])
        AC = np.array([cx-ax, cy-ay])
        BA = np.array([ax-bx, ay-by])
        BC = np.array([cx-bx, cy-by])
    
        def angle_between(u, v):
            du = np.linalg.norm(u)
            dv = np.linalg.norm(v)
            cosang = float(np.dot(u, v) / (du * dv))
            cosang = max(-1.0, min(1.0, cosang))
            return math.degrees(math.acos(cosang))
    
        ang_A = angle_between(AB, AC)
        ang_B = angle_between(BA, BC)
        # "close to 90 degrees" -> within 5 degrees is a reasonable interpretation
        assert abs(ang_A - 90.0) < 5.0, f"Base angle at A: expected ~90°, got {ang_A}°"
        assert abs(ang_B - 90.0) < 5.0, f"Base angle at B: expected ~90°, got {ang_B}°"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670466/gpt_generated.stl')
