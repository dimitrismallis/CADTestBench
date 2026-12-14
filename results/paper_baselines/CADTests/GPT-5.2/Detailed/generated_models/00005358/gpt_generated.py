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
        height = 0.01463
        od = 1.5
        id_ = 1.45232
        ro = od / 2.0
        ri = id_ / 2.0
    
        # --- Step 1: Outer cylinder (disk) ---
        result = cq.Workplane("XY").circle(ro).extrude(height)
    
        # --- Step 2: Cut inner through-hole ---
        result = result.faces(">Z").workplane().hole(id_)
    
        # --- Final object verification ---
        TOL = 1e-4  # keep tight; geometry is simple and dimensions are small
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box dimensions
        assert abs(bb.xlen - od) < TOL, f"Overall X (OD): expected {od}, got {bb.xlen}"
        assert abs(bb.ylen - od) < TOL, f"Overall Y (OD): expected {od}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z (height): expected {height}, got {bb.zlen}"
    
        # Should be centered around origin in X/Y, and sit on Z=0..height
        assert abs((bb.xmin + bb.xmax) * 0.5) < TOL, f"Centering X: expected 0, got {(bb.xmin + bb.xmax) * 0.5}"
        assert abs((bb.ymin + bb.ymax) * 0.5) < TOL, f"Centering Y: expected 0, got {(bb.ymin + bb.ymax) * 0.5}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: outer cylinder + inner cylinder = 2
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (inner+outer), got {cyl_faces}"
    
        # Volume check vs analytic ring volume
        expected_vol = math.pi * height * (ro**2 - ri**2)
        actual_vol = solid.Volume()
        assert expected_vol > 0, f"Expected volume should be positive, got {expected_vol}"
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-3, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Containment sanity: point between radii should be inside; points inside hole and outside OD should be outside
        mid_r = (ro + ri) * 0.5
        z_mid = height * 0.5
        assert solid.isInside((mid_r, 0, z_mid), tolerance=1e-7), "Containment: expected point in ring wall to be inside, but it was outside"
        assert not solid.isInside((ri * 0.5, 0, z_mid), tolerance=1e-7), "Containment: expected point in hole to be outside, but it was inside"
        assert not solid.isInside((ro * 1.05, 0, z_mid), tolerance=1e-7), "Containment: expected point outside OD to be outside, but it was inside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00005358/gpt_generated.stl')
