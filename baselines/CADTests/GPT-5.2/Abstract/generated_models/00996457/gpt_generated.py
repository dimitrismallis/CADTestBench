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
        R_outer = 20.0
        center_offset = 15.0
        thickness = 10.0
        R_inner = 8.0
    
        assert 0 < center_offset < 2 * R_outer
        assert 0 < center_offset < 2 * R_inner
        assert R_inner < R_outer
    
        centers = [(-center_offset / 2, 0.0), (center_offset / 2, 0.0)]
    
        # --- Step 1: Sketch outer lens (two overlapping equal circles) ---
        # --- Step 2: Subtract inner lens (two overlapping smaller circles at same centers) ---
        sk = (
            cq.Sketch()
            .push(centers).circle(R_outer, mode="a")
            .push(centers).circle(R_inner, mode="s")
        )
    
        # --- Step 3: Extrude to 3D ---
        result = cq.Workplane("XY").placeSketch(sk).extrude(thickness)
    
        # --- Final object verification ---
        TOL = 1e-2
        s = result.val()
        bb = s.BoundingBox()
    
        exp_x = 2 * R_outer + center_offset
        exp_y = 2 * R_outer
        exp_z = thickness
        assert abs(bb.xlen - exp_x) < TOL, f"BB X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"BB Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"BB Z length: expected {exp_z}, got {bb.zlen}"
    
        c = s.Center()
        assert abs(c.x - 0.0) < TOL, f"Center X: expected 0, got {c.x}"
        assert abs(c.y - 0.0) < TOL, f"Center Y: expected 0, got {c.y}"
        assert abs(c.z - thickness / 2) < TOL, f"Center Z: expected {thickness/2}, got {c.z}"
    
        # Expect 2 planar faces and 4 cylindrical faces (2 outer + 2 inner)
        plane_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        assert plane_faces == 2, f"Planar faces: expected 2 (top & bottom), got {plane_faces}"
        assert cyl_faces == 4, f"Cylindrical faces: expected 4 (2 outer + 2 inner), got {cyl_faces}"
    
        # Volume check against analytic lens union area formula
        def lens_area(r: float, d: float) -> float:
            inter = 2 * r * r * math.acos(d / (2 * r)) - 0.5 * d * math.sqrt(max(0.0, 4 * r * r - d * d))
            return 2 * math.pi * r * r - inter
    
        exp_vol = thickness * (lens_area(R_outer, center_offset) - lens_area(R_inner, center_offset))
        actual_vol = s.Volume()
        rel_err = abs(actual_vol - exp_vol) / exp_vol
        assert rel_err < 0.01, f"Volume: expected {exp_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4%})"
    
        # Containment checks: point in material vs point in hole
        assert s.isInside((0, R_outer * 0.6, thickness * 0.5), tolerance=1e-6), \
            "Containment: expected point inside solid material, but it is not."
        assert not s.isInside((0, 0, thickness * 0.5), tolerance=1e-6), \
            "Containment: expected center point to be in hole (not inside solid), but it is inside."
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00996457/gpt_generated.stl')
