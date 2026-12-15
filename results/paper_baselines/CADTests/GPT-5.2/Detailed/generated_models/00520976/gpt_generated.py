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
        base_xy = 0.75
        base_h = 0.25
    
        cut_xy = 0.15  # ~1/5 of base
        cut_depth = 0.5  # negative extrude amount (downward from top face)
    
        # --- Step 1: Base square prism (0.75 x 0.75 x 0.25), centered on origin ---
        result = cq.Workplane("XY").rect(base_xy, base_xy).extrude(base_h)
    
        # --- Step 2: Corner cut profile on top face, positioned so top-right corners touch ---
        # Base top-right corner in XY (since base is centered): (base_xy/2, base_xy/2)
        # For a centered small square, to make its top-right corner touch that point:
        # its center is offset by (-cut_xy/2, -cut_xy/2) from the touch point.
        corner_touch = (base_xy / 2.0, base_xy / 2.0)
        cut_center = (corner_touch[0] - cut_xy / 2.0, corner_touch[1] - cut_xy / 2.0)
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(cut_center[0], cut_center[1])
            .rect(cut_xy, cut_xy)
            .cutBlind(-cut_depth)  # cut downward into the part
        )
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents should remain those of the original base (cut is internal to extents)
        assert abs(bb.xlen - base_xy) < TOL, f"X length: expected {base_xy}, got {bb.xlen}"
        assert abs(bb.ylen - base_xy) < TOL, f"Y length: expected {base_xy}, got {bb.ylen}"
        assert abs(bb.zlen - base_h) < TOL, f"Z height: expected {base_h}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - base_h) < TOL, f"Z max: expected {base_h}, got {bb.zmax}"
    
        # Volume: base minus the removed rectangular prism at the corner (cut goes through full height)
        base_vol = base_xy * base_xy * base_h
        removed_vol = cut_xy * cut_xy * base_h
        expected_vol = base_vol - removed_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 2e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Planar faces count: base box has 6 faces; the corner cut adds 2 new vertical faces,
        # and modifies (but does not increase count of) top and two side faces => total 8 planar faces.
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 8, f"Planar faces: expected 8, got {plane_faces}"
    
        # Check that the "missing chunk" region is indeed outside the solid:
        # pick a point inside the would-be removed block, safely away from boundaries.
        x_probe = base_xy / 2.0 - cut_xy / 4.0
        y_probe = base_xy / 2.0 - cut_xy / 4.0
        z_probe = base_h / 2.0
        assert not solid.isInside((x_probe, y_probe, z_probe), tolerance=1e-7), (
            f"Cut region containment: expected point {(x_probe, y_probe, z_probe)} to be outside solid"
        )
    
        # And a point well inside the remaining main body should be inside
        assert solid.isInside((0.0, 0.0, base_h / 2.0), tolerance=1e-7), (
            "Main body containment: expected (0,0,base_h/2) to be inside solid"
        )
    
        # Center of mass should shift slightly toward -X,-Y due to missing +X,+Y corner volume
        com = cq.Shape.centerOfMass(solid)
        assert com.x < 0 and com.y < 0, f"Center of mass: expected x<0,y<0, got ({com.x},{com.y})"
        assert abs(com.z - base_h/2.0) < TOL, f"COM z: expected {base_h/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520976/gpt_generated.stl')
