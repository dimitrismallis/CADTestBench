import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        L = 0.75
        W = 0.75
        H = 0.1875
    
        # Assumption (prompt doesn't specify leg thickness):
        # equal-leg L with thickness half of overall size
        t = 0.375
        cut_w = L - t
        cut_h = W - t
    
        # Cutout centered in the top-right corner region of the centered outer square
        cx = (t / 2.0) + (cut_w / 2.0)
        cy = (t / 2.0) + (cut_h / 2.0)
    
        # Expected final volume: outer prism minus removed corner prism
        expected_area = (L * W) - (cut_w * cut_h)
        expected_vol = expected_area * H
    
        TOL = 1e-6
    
        # --- Step 1: Create outer prism by extruding a centered square ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        expected_vol1 = (L * W) * H
        print(f"[Step 1 - Outer prism] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Outer prism] Expected: x={L:.6f}, y={W:.6f}, z={H:.6f}")
        print(f"[Step 1 - Outer prism] Volume: {vol1:.9f}, Expected: {expected_vol1:.9f}")
        print(f"[Step 1 - Outer prism] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Outer prism] PASS={abs(bb1.xlen-L)<1e-4 and abs(bb1.ylen-W)<1e-4 and abs(bb1.zlen-H)<1e-4}")
    
        # --- Step 2: Cut corner prism through all to form the L ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(cx, cy)
            .rect(cut_w, cut_h)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        print(f"[Step 2 - Corner cut to form L] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Corner cut to form L] Expected bounds unchanged: x={L:.6f}, y={W:.6f}, z={H:.6f}")
        print(f"[Step 2 - Corner cut to form L] Volume: {vol2:.9f}, Expected: {expected_vol:.9f}")
        print(f"[Step 2 - Corner cut to form L] Faces: {result.faces().size()} (expected: >6)")
        print(f"[Step 2 - Corner cut to form L] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print(f"[Step 2 - Corner cut to form L] PASS={abs(bb2.xlen-L)<1e-4 and abs(bb2.ylen-W)<1e-4 and abs(bb2.zlen-H)<1e-4 and abs(vol2-expected_vol)/expected_vol < 1e-4}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        ctr = result.val().Center()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
    
        # Outer bounds centered on origin in X/Y
        assert abs((bb.xmin + bb.xmax) / 2.0) < 1e-9, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < 1e-9, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
    
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Extrusion from z=0 to z=H should yield z center at H/2
        assert abs(ctr.z - (H / 2.0)) < TOL, f"Center z: expected {H/2}, got {ctr.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520150/gpt_generated.stl')
