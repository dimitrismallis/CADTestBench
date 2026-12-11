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
        outer_d = 80.0          # large diameter
        height = 20.0           # shorter than diameter
        hole_d = 12.0           # small centered cutout
        assert outer_d > height, "Design intent violated: outer diameter must be larger than height"
        assert hole_d < outer_d, "Design intent violated: hole diameter must be smaller than outer diameter"
    
        outer_r = outer_d / 2.0
        hole_r = hole_d / 2.0
    
        # --- Step 1: Create the large, short cylinder (solid) ---
        result = cq.Workplane("XY").circle(outer_r).extrude(height)
    
        # --- Step 2: Add a small circular cutout at the center, through the full height ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks (cylinder axis is +Z, base on XY)
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
    
        # Extents: should start at z=0 and end at z=height (because we extruded from XY plane)
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
    
        # Centering: solid should be centered on X/Y origin
        cen = solid.CenterOfBoundBox()
        assert abs(cen.x) < TOL, f"Center X: expected 0, got {cen.x}"
        assert abs(cen.y) < TOL, f"Center Y: expected 0, got {cen.y}"
        assert abs(cen.z - height/2.0) < TOL, f"Center Z: expected {height/2.0}, got {cen.z}"
    
        # Face type checks: expect 2 cylindrical faces (outer wall + inner hole wall)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer + hole), got {cyl_faces}"
    
        # Expect exactly two planar faces parallel to XY (top and bottom)
        planar_z_faces = result.faces("|Z").size()
        assert planar_z_faces == 2, f"Planar faces parallel to XY (|Z): expected 2 (top+bottom), got {planar_z_faces}"
    
        # Volume check against analytic cylinder-with-hole volume
        expected_vol = math.pi * (outer_r**2 - hole_r**2) * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.005, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}, rel_err={rel_err:.6f}"
        )
    
        # Sanity: points inside/outside to confirm hole exists and body exists
        # - point on axis should be void (inside hole)
        assert solid.isInside((0, 0, height/2.0), tolerance=1e-6) is False, \
            "Containment: expected center axis point to be outside solid (in through-hole), but it is inside"
    
        # - point between hole and outer wall should be solid
        r_test = (hole_r + outer_r) / 2.0
        assert solid.isInside((r_test, 0, height/2.0), tolerance=1e-6) is True, \
            "Containment: expected mid-radius point to be inside solid, but it is outside"
    
        # - point outside outer radius should be void
        assert solid.isInside((outer_r + 1.0, 0, height/2.0), tolerance=1e-6) is False, \
            "Containment: expected point outside outer radius to be outside solid, but it is inside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00001490/gpt_generated.stl')
