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
        L = 0.668421   # length in X
        W = 0.334211   # width in Y
        H = 0.668421   # extrusion height in Z
    
        circle_d = 0.2625  # 70% of 0.375
        r = circle_d / 2.0
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: Circular cutout at top-right corner, thru-all (quarter-cylinder removal) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(L/2.0, W/2.0)
            .circle(r)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should remain full rectangle footprint and extruded height
        assert abs(bb.xlen - L) < TOL, f"Overall X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z: expected {H}, got {bb.zlen}"
    
        # Expected volume = full prism - quarter cylinder volume
        prism_vol = L * W * H
        quarter_cyl_vol = (math.pi * r * r * H) / 4.0
        expected_vol = prism_vol - quarter_cyl_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 5e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol} "
            f"(prism {prism_vol}, quarter_cyl {quarter_cyl_vol})"
        )
    
        # Should be exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # There should be one cylindrical face from the quarter-cylinder cut
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (quarter-cylinder cut), got {cyl_faces}"
    
        # The cut creates circular edges on both top and bottom faces (two arcs)
        circ_edges = result.edges("%Circle").size()
        assert circ_edges == 2, f"Circular edges: expected 2 (top+bottom arcs), got {circ_edges}"
    
        # Check that material near the removed corner is indeed missing (point should be outside).
        probe = (L/2.0 - 0.1*r, W/2.0 - 0.1*r, H/2.0)
        assert solid.isInside(probe, tolerance=1e-9) is False, (
            f"Cutout presence: expected point {probe} to be outside (removed), but it is inside"
        )
    
        # And a point well away from the cut should be inside.
        safe_point = (-L/4.0, 0.0, H/2.0)
        assert solid.isInside(safe_point, tolerance=1e-9) is True, (
            f"Base material: expected point {safe_point} to be inside, but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00685823/gpt_generated.stl')
