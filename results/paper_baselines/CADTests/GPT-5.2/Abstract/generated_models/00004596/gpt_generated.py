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
        outer_r = 10.0
        inner_r = 2.0   # small inner radius
        height = 120.0  # long cylinder
    
        assert inner_r > 0 and outer_r > inner_r and height > 0
    
        # --- Step 1: Create the outer solid cylinder ---
        result = cq.Workplane("XY").cylinder(height, outer_r)
    
        # --- Step 2: Cut a coaxial inner cylinder through all to make it hollow ---
        result = result.faces(">Z").workplane().hole(2 * inner_r)
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - 2 * outer_r) < TOL, f"X size: expected {2*outer_r}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * outer_r) < TOL, f"Y size: expected {2*outer_r}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z size: expected {height}, got {bb.zlen}"
    
        # Centering (default cylinder is centered on origin)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x:.4f},{c.y:.4f},{c.z:.4f})"
        )
    
        # Top and bottom planar faces: annuli should still be planar
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Cylindrical faces: outer wall + inner wall = 2
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical face count: expected 2 (outer+inner), got {cyl_faces}"
    
        # Volume check vs analytic tube volume
        expected_vol = math.pi * height * (outer_r**2 - inner_r**2)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4%})"
    
        # Ensure the bore exists by checking a point on axis is NOT inside, but a point in wall is inside
        assert not solid.isInside((0, 0, 0), tolerance=1e-6), "Bore check: expected axis point (0,0,0) to be hollow (not inside)"
        mid_r = (inner_r + outer_r) / 2
        assert solid.isInside((mid_r, 0, 0), tolerance=1e-6), (
            f"Wall check: expected point at r={mid_r} to be inside material"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00004596/gpt_generated.stl')
