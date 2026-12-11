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
        # --- Parameters (units as given) ---
        cyl_d = 1.27949
        cyl_r = cyl_d / 2.0
        cyl_h = 1.0  # not specified; chosen as a simple default height
    
        rect_len = 0.787604  # along X
        rect_wid = 0.506095  # along Y
    
        # --- Step 1: Base cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_h, cyl_r)
    
        # --- Step 2: Centered rectangular through-cut (empty rectangle) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(rect_len, rect_wid)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box should match cylinder diameter and height
        assert abs(bb.xlen - cyl_d) < TOL, f"X size: expected {cyl_d}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_d) < TOL, f"Y size: expected {cyl_d}, got {bb.ylen}"
        assert abs(bb.zlen - cyl_h) < TOL, f"Z size: expected {cyl_h}, got {bb.zlen}"
    
        # Model should remain centered at origin (symmetry)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x}, {c.y}, {c.z})"
        )
    
        # Volume check: cylinder volume minus rectangular prism volume
        expected_vol = (math.pi * cyl_r * cyl_r * cyl_h) - (rect_len * rect_wid * cyl_h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 5e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Ensure there is a through-void at the center:
        # point at the centerline should be outside the solid because of the cut
        assert solid.isInside((0, 0, 0), tolerance=1e-7) is False, (
            "Center void: expected point (0,0,0) to be outside solid due to through-cut, "
            f"but isInside returned True"
        )
    
        # Ensure material exists away from the cut but within the cylinder
        # pick a point inside the cylinder radius but outside the rectangular cut half-width
        test_pt = (0, (rect_wid / 2.0) + 0.05, 0)  # y just outside rectangle, x=0
        assert (test_pt[1] < cyl_r - 1e-6), (
            f"Test point selection invalid: y={test_pt[1]} should be inside cylinder radius {cyl_r}"
        )
        assert solid.isInside(test_pt, tolerance=1e-7) is True, (
            f"Material check: expected point {test_pt} to be inside solid, but it was outside"
        )
    
        # Face sanity: at least one cylindrical face should exist (outer surface)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >= 1 (outer wall), got {cyl_faces}"
    
        # Planar faces: top and bottom + additional planar faces from the rectangular cut
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 2, f"Planar faces: expected at least 2 (top & bottom), got {plane_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00039227/gpt_generated.stl')
