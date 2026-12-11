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
        height = 0.09494
        outer_d = 1.5
        inner_d = 0.93038
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        # --- Step 1: Create the outer cylinder (centered on origin) ---
        result = cq.Workplane("XY").cylinder(height, outer_r)
    
        # --- Step 2: Cut the central through-hole ---
        # Use the top face workplane to place the hole on axis, through all.
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(inner_d)
    
        # --- Final object verification ---
        TOL = 1e-4  # tight; dimensions are small and exact by construction
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.zlen - height) < TOL, f"Overall Z height: expected {height}, got {bb.zlen}"
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X diameter: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y diameter: expected {outer_d}, got {bb.ylen}"
    
        # Centering (object should be centered at origin in X/Y, and symmetric in Z)
        c_bb = solid.CenterOfBoundBox()
        assert abs(c_bb.x) < TOL, f"BB center X: expected 0, got {c_bb.x}"
        assert abs(c_bb.y) < TOL, f"BB center Y: expected 0, got {c_bb.y}"
        assert abs(c_bb.z) < TOL, f"BB center Z: expected 0, got {c_bb.z}"
    
        # Volume check (outer cylinder minus inner cylinder)
        expected_vol = math.pi * height * (outer_r**2 - inner_r**2)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 5e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Face topology checks:
        # For a simple washer: 4 faces total -> top annulus plane, bottom annulus plane,
        # outer cylindrical face, inner cylindrical face.
        assert result.faces().size() == 4, f"Face count: expected 4, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 2, f"Planar face count: expected 2, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 2, f"Cylindrical face count: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Ensure the center point is not inside solid due to the through-hole
        assert not solid.isInside((0, 0, 0), tolerance=1e-7), "Hole check: expected (0,0,0) to be outside (in void), but it is inside"
    
        # Ensure material exists between inner and outer radii at mid-height
        mid_z = 0.0
        assert solid.isInside(( (inner_r + outer_r) / 2.0, 0, mid_z), tolerance=1e-7), \
            "Material check: expected point in ring thickness to be inside solid, but it is outside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00003801/gpt_generated.stl')
