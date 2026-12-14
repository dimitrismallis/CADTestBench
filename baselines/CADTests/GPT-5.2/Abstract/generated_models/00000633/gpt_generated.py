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
        length = 80.0
        width = 50.0
        thickness = 6.0
        hole_d = 20.0
    
        # --- Step 1: Create rectangular plate (centered on origin) ---
        result = cq.Workplane("XY").box(length, width, thickness, centered=True)
    
        # --- Step 2: Cut a circular through-hole at the center ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - length) < TOL, f"Overall X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Overall Y length: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z length: expected {thickness}, got {bb.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Hole evidence: one cylindrical face (the wall of the through hole)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (through-hole wall), got {cyl_faces}"
    
        # Top/bottom planar faces parallel to XY: exactly 2
        top_bottom = result.faces("|Z").size()
        assert top_bottom == 2, f"Faces parallel to XY (|Z): expected 2 (top & bottom), got {top_bottom}"
    
        # Centering: center of mass should remain at origin due to symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass: expected near (0,0,0), got ({com.x}, {com.y}, {com.z})"
        )
    
        # Volume check against analytic expectation
        expected_vol = (length * width * thickness) - (math.pi * (hole_d / 2) ** 2 * thickness)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Containment checks:
        # - center must be void (inside the hole)
        assert not solid.isInside((0, 0, 0), tolerance=1e-6), (
            "Hole check: expected (0,0,0) to be outside solid (in hole), but it is inside"
        )
    
        # - points well away from the hole but within plate footprint must be solid
        # choose points near corners, but not too close to edges to avoid tolerance ambiguity
        px = length * 0.35
        py = width * 0.35
        test_points = [( px,  py, 0), ( px, -py, 0), (-px,  py, 0), (-px, -py, 0)]
        for p in test_points:
            assert solid.isInside(p, tolerance=1e-6), f"Material check: expected point {p} to be inside solid, but it is outside"
    
        # - a point within the hole radius should be void
        r_inside_hole = (hole_d / 2) * 0.5
        assert not solid.isInside((r_inside_hole, 0, 0), tolerance=1e-6), (
            f"Hole radius check: expected point ({r_inside_hole},0,0) to be outside solid, but it is inside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00000633/gpt_generated.stl')
