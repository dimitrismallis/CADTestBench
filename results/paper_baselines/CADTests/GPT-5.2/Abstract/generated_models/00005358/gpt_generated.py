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
        outer_d = 30.0
        inner_d = 20.0
        height = 5.0
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        # --- Step 1: Outer cylinder (ring blank) ---
        result = cq.Workplane("XY").cylinder(height, outer_r)
    
        # --- Step 2: Subtract inner cylinder to create through-hole ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(inner_d)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
    
        # Centering in XY and symmetric in Z about origin (default cylinder is centered)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, f"Center: expected ~(0,0,0), got ({c.x},{c.y},{c.z})"
        assert abs(bb.zmax - height/2.0) < TOL, f"Z max: expected {height/2.0}, got {bb.zmax}"
        assert abs(bb.zmin + height/2.0) < TOL, f"Z min: expected {-height/2.0}, got {bb.zmin}"
    
        # Cylindrical faces: outer curved surface + inner curved surface = 2
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer+inner), got {cyl_faces}"
    
        # Planar faces: top annulus + bottom annulus = 2
        top_faces = result.faces(">Z").size()
        bot_faces = result.faces("<Z").size()
        assert top_faces == 1, f"Top faces (>Z): expected 1, got {top_faces}"
        assert bot_faces == 1, f"Bottom faces (<Z): expected 1, got {bot_faces}"
    
        # Volume check (annular cylinder)
        expected_vol = math.pi * height * (outer_r**2 - inner_r**2)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Basic inside/outside point checks
        assert solid.isInside((0, 0, 0), tolerance=1e-6) is False, "Inside check: expected center point to be in hole (not inside solid)"
        assert solid.isInside((outer_r - 0.5, 0, 0), tolerance=1e-6) is True, "Inside check: expected point near outer radius to be inside solid"
        assert solid.isInside((outer_r + 0.5, 0, 0), tolerance=1e-6) is False, "Inside check: expected point outside outer radius to be outside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00005358/gpt_generated.stl')
