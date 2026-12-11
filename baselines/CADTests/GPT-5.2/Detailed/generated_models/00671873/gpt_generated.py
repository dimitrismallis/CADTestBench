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
        base_len = 0.75
        width_y = 0.658737
        base_h = 0.284211
    
        top_len = 0.347368
        top_h = 0.135789
    
        total_h_z = base_h + top_h
    
        # --- Step 1: Create connected side profile (XZ plane) from two rectangles (pending wires) ---
        profile = (
            cq.Workplane("XZ")
            .center(0, base_h / 2.0)
            .rect(base_len, base_h)
            # Move to top rectangle center (relative move from current center)
            .center(0, (base_h + top_h / 2.0) - (base_h / 2.0))
            .rect(top_len, top_h)
            .combine()
        )
    
        # --- Step 2: Extrude the profile to create the 3D pedestal (along Y) ---
        # Use both=True but extrude half-distance so the *total* thickness equals width_y.
        result = profile.extrude(width_y / 2.0, both=True)
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - base_len) < TOL, f"Overall X length: expected {base_len}, got {bb.xlen}"
        assert abs(bb.ylen - width_y) < TOL, f"Overall Y width: expected {width_y}, got {bb.ylen}"
        assert abs(bb.zlen - total_h_z) < TOL, f"Overall Z height: expected {total_h_z}, got {bb.zlen}"
    
        # Exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume = width * (area of XZ profile)
        expected_vol = width_y * (base_len * base_h + top_len * top_h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-5, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Centering/symmetry expectations
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"CenterOfBoundBox X: expected 0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"CenterOfBoundBox Y: expected 0, got {cbb.y}"
        assert abs(cbb.z - total_h_z / 2.0) < TOL, f"CenterOfBoundBox Z: expected {total_h_z/2.0}, got {cbb.z}"
    
        # All faces should be planar
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == result.faces().size(), (
            f"Planar faces: expected all faces planar ({result.faces().size()}), got {plane_faces}"
        )
    
        # Face count for a 2-step prism (cross-section with 8 edges => 8 side faces + 2 end faces = 10)
        face_count = result.faces().size()
        assert face_count == 10, f"Face count: expected 10, got {face_count}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00671873/gpt_generated.stl')
