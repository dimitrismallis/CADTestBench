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
        # Units: treat "units" as mm (CadQuery default). Using given values directly.
        L = 1.125
        W = 1.5
        H = 0.06
    
        slot_L = 0.3825
        slot_W = 0.7575
        slot_D = 0.03  # depth; must be < H
    
        TOL = 1e-6
    
        # --- Step 1: Base rectangle sketch and extrude to height H ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = L * W * H
        print(f"[Step 1 - Base] BoundingBox (x,y,z): ({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f})")
        print(f"[Step 1 - Base] Expected dims (L,W,H): ({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Base] Volume: {s1.Volume():.9f}, expected: {expected_vol1:.9f}")
        print(f"[Step 1 - Base] Faces: {result.faces().size()} (expected 6 for a simple box-like extrusion)")
        pass_dims1 = (abs(bb1.xlen - L) < 1e-5 and abs(bb1.ylen - W) < 1e-5 and abs(bb1.zlen - H) < 1e-5)
        pass_vol1 = abs(s1.Volume() - expected_vol1) / expected_vol1 < 1e-6
        print(f"[Step 1 - Base] {'PASS' if (pass_dims1 and pass_vol1 and result.faces().size()==6) else 'MISMATCH: base geometry not as expected'}")
    
        # --- Step 2: Slot sketch on top face and cut to depth slot_D ---
        # Use cutBlind with negative distance from the top face workplane (normal +Z).
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(slot_L, slot_W)
            .cutBlind(-slot_D)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_slot_vol = slot_L * slot_W * slot_D
        expected_vol2 = expected_vol1 - expected_slot_vol
        print(f"[Step 2 - Slot cut] BoundingBox (x,y,z): ({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f})")
        print(f"[Step 2 - Slot cut] Expected overall dims unchanged: ({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 2 - Slot cut] Volume: {s2.Volume():.9f}, expected: {expected_vol2:.9f}")
        print(f"[Step 2 - Slot cut] Faces total: {result.faces().size()} (expected > 6 after introducing slot)")
        print(f"[Step 2 - Slot cut] Planar faces: {result.faces('%Plane').size()} (expected >= 6)")
        pass_dims2 = (abs(bb2.xlen - L) < 1e-5 and abs(bb2.ylen - W) < 1e-5 and abs(bb2.zlen - H) < 1e-5)
        pass_vol2 = abs(s2.Volume() - expected_vol2) / expected_vol2 < 1e-5
        pass_faces2 = result.faces().size() > 6
        print(f"[Step 2 - Slot cut] {'PASS' if (pass_dims2 and pass_vol2 and pass_faces2) else 'MISMATCH: slot cut not as expected'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Dimension checks
        assert abs(bb.xlen - L) < 1e-6, f"Overall length (X): expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 1e-6, f"Overall width (Y): expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < 1e-6, f"Overall height (Z): expected {H}, got {bb.zlen}"
    
        # Slot depth sanity
        assert slot_D < H - TOL, f"Slot depth must be less than base height: depth={slot_D}, height={H}"
    
        # Volume checks (base minus rectangular slot prism)
        expected_final_vol = expected_vol1 - expected_slot_vol
        actual_final_vol = final.Volume()
        assert abs(actual_final_vol - expected_final_vol) / expected_final_vol < 1e-5, (
            f"Volume: expected {expected_final_vol}, got {actual_final_vol}"
        )
    
        # Face checks: should have more than 6 faces due to recess
        face_count = result.faces().size()
        assert face_count > 6, f"Face count: expected > 6 after slot cut, got {face_count}"
    
        # Top and bottom faces should exist and remain planar
        assert result.faces(">Z").size() >= 1, "Expected at least one top face after slot cut"
        assert result.faces("<Z").size() == 1, f"Expected exactly one bottom face, got {result.faces('<Z').size()}"
        assert result.faces(">Z").faces("%Plane").size() >= 1, "Expected planar top face(s)"
        assert result.faces("<Z").faces("%Plane").size() == 1, "Expected planar bottom face"
    
        # Center of mass should remain at x=0,y=0 due to symmetry of centered slot
        com = cq.Shape.centerOfMass(final)
        assert abs(com.x) < 1e-8 and abs(com.y) < 1e-8, f"Center of mass XY: expected (0,0), got ({com.x},{com.y})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997580/gpt_generated.stl')
