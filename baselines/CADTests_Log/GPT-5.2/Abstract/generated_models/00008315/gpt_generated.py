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
        # Parameters: "tall, very long, very narrow"
        L = 300.0   # very long (X)
        W = 10.0    # very narrow (Y)
        H = 80.0    # tall (Z)
    
        TOL = 1e-3
    
        # --- Step 1: Create rectangular prism (centered at origin) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = L * W * H
        face_cnt = result.faces().size()
        solid_cnt = result.solids().size()
        planar_face_cnt = result.faces("%Plane").size()
    
        print("[Step 1 - Rectangular prism] BoundingBox (mm): "
              f"xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, zlen={bb.zlen:.3f}")
        print(f"[Step 1 - Rectangular prism] Expected dims (mm): x={L:.3f}, y={W:.3f}, z={H:.3f}")
        print(f"[Step 1 - Rectangular prism] Volume: {vol:.3f} (expected: {expected_vol:.3f})")
        print(f"[Step 1 - Rectangular prism] Solids: {solid_cnt} (expected: 1)")
        print(f"[Step 1 - Rectangular prism] Faces: {face_cnt} (expected: 6)")
        print(f"[Step 1 - Rectangular prism] Planar faces: {planar_face_cnt} (expected: 6)")
        dims_ok = (abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - H) < TOL)
        vol_ok = abs(vol - expected_vol) / expected_vol < 1e-6
        faces_ok = (face_cnt == 6 and planar_face_cnt == 6)
        solids_ok = (solid_cnt == 1)
        print(f"[Step 1 - Rectangular prism] {'PASS' if (dims_ok and vol_ok and faces_ok and solids_ok) else 'MISMATCH: geometry not as expected'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        expected_vol = L * W * H
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Ensure proportions match the "very long, very narrow, tall" intent
        assert (L / W) >= 20.0, f"Proportion L/W: expected >= 20, got {L/W}"
        assert (H / W) >= 5.0, f"Proportion H/W: expected >= 5, got {H/W}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00008315/gpt_generated.stl')
