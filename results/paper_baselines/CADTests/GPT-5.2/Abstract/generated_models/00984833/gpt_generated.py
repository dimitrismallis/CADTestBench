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
        L = 80.0          # overall length (X)
        W1 = 40.0         # base width (Y)
        W2 = 32.0         # top width (Y), smaller than W1
        H = 10.0          # extrusion height for each tier
    
        assert W2 < W1
    
        # --- Step 1: Base rectangle sketch on XY and extrude up ---
        result = cq.Workplane("XY").rect(L, W1).extrude(H)
    
        # --- Step 2: On top face, sketch smaller rectangle (same length, smaller width), centered, extrude same height ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(L, W2)
            .extrude(H)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: length unchanged, width governed by base, total height doubled
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W1) < TOL, f"Overall Y width: expected {W1}, got {bb.ylen}"
        assert abs(bb.zlen - (2 * H)) < TOL, f"Overall Z height: expected {2*H}, got {bb.zlen}"
    
        # Centered on origin in X and Y
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center X: expected 0, got {c.x}"
        assert abs(c.y) < TOL, f"Center Y: expected 0, got {c.y}"
    
        # Z center-of-mass is volume-weighted because upper tier has smaller width
        V1 = L * W1 * H
        V2 = L * W2 * H
        z1 = H / 2.0
        z2 = H + H / 2.0
        expected_cz = (V1 * z1 + V2 * z2) / (V1 + V2)
        assert abs(c.z - expected_cz) < TOL, f"Center Z: expected {expected_cz}, got {c.z}"
    
        # Volume: base prism + top prism (no overlap in Z)
        expected_vol = V1 + V2
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Planar faces count for this stepped prism is deterministic:
        # 1 bottom
        # 1 very top
        # 2 long side faces spanning full 2H (y = ±W2/2 region is full height, but these are still single planar faces)
        # 2 short side faces lower tier (at x = ±L/2, from z=0..H, y spanning ±W1/2)
        # 2 short side faces upper tier (at x = ±L/2, from z=H..2H, y spanning ±W2/2)
        # 2 exposed step faces at z=H (left/right strips)
        # Total = 10
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 10, f"Planar faces: expected 10, got {planar_faces}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # +Z planar faces: 1 top + 2 step faces = 3
        top_facing = result.faces("+Z").size()
        assert top_facing == 3, f"+Z faces: expected 3 (2 step + 1 top), got {top_facing}"
    
        # Feature-specific containment: in the upper half, the outer "overhang corners" should be empty
        # Choose a point that is inside the base footprint but outside the upper tier footprint at z=1.5H.
        test_pt_void = (0.0, (W2 / 2.0 + W1 / 2.0) / 2.0, 1.5 * H)
        assert not solid.isInside(test_pt_void, tolerance=1e-6), (
            f"Step void check: expected point {test_pt_void} to be outside solid, but it is inside"
        )
        # And a point within the upper tier should be inside at the same Z
        test_pt_solid = (0.0, 0.0, 1.5 * H)
        assert solid.isInside(test_pt_solid, tolerance=1e-6), (
            f"Upper tier check: expected point {test_pt_solid} to be inside solid, but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00984833/gpt_generated.stl')
