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
        # --- Parameters (chosen since prompt gives no dimensions) ---
        outer_d = 60.0
        inner_d = 30.0
        height = 15.0
    
        assert inner_d < outer_d
    
        r_out = outer_d / 2.0
        r_in = inner_d / 2.0
    
        # --- Step 1: Create annulus (ring) profile on XY plane ---
        # Make an outer circle, then cut an inner circle to form an annulus wire/face.
        annulus = (
            cq.Workplane("XY")
            .circle(r_out)
            .circle(r_in)
            .extrude(height)
        )
    
        result = annulus
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
    
        # Centering: should be centered about origin in X/Y, and from z=0..height (default extrude)
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
    
        # Volume check: outer cylinder minus inner cylinder
        expected_vol = math.pi * height * (r_out**2 - r_in**2)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Face/type checks for a simple extruded annulus:
        # - 2 planar annulus faces (top and bottom)
        # - 2 cylindrical faces (outer and inner walls)
        assert result.faces("%Plane").size() == 2, (
            f"Planar faces: expected 2 (top/bottom), got {result.faces('%Plane').size()}"
        )
        assert result.faces("%Cylinder").size() == 2, (
            f"Cylindrical faces: expected 2 (inner/outer), got {result.faces('%Cylinder').size()}"
        )
    
        # The central hole should be empty: point on axis should be outside solid
        assert not solid.isInside((0, 0, height / 2.0), tolerance=1e-6), (
            "Central void: expected point on axis to be outside solid, but it is inside"
        )
        # But material should exist in the ring: pick a point between radii
        mid_r = (r_out + r_in) / 2.0
        assert solid.isInside((mid_r, 0, height / 2.0), tolerance=1e-6), (
            "Ring material: expected mid-radius point to be inside solid, but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00003801/gpt_generated.stl')
