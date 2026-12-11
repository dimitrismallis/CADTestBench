import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        H = 20.0
        W = 3.0 * H
        D = 4.0  # small depth
    
        # Cutouts: interpret "length" along the edge (Y direction).
        inset = 6.0
    
        # Choose values that satisfy Ll=3*Lr and also Ll < H so the overall width remains W
        Lr = 5.0
        Ll = 3.0 * Lr  # 15.0
    
        # Additional safety to maintain some side material at extreme x=±W/2
        # (cutouts must not cover full height)
        if Ll >= H:
            # force to be slightly smaller than H
            Ll = 0.9 * H
            Lr = Ll / 3.0
    
        # --- Step 1: Base plate ---
        result = cq.Workplane("XY").box(W, H, D, centered=True)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        exp_vol1 = W * H * D
        print(f"[Step 1 - Base plate] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} (expected {W:.2f} x {H:.2f} x {D:.2f})")
        print(f"[Step 1 - Base plate] Volume: {vol1:.2f} (expected {exp_vol1:.2f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected 6)")
        ok1 = (abs(bb1.xlen - W) < 1e-6 and abs(bb1.ylen - H) < 1e-6 and abs(bb1.zlen - D) < 1e-6)
        ok1v = abs(vol1 - exp_vol1) / exp_vol1 < 1e-9
        print(f"[Step 1 - Base plate] {'PASS' if (ok1 and ok1v and result.faces().size()==6) else 'MISMATCH: base plate incorrect'}")
    
        # --- Step 2: Cutouts (side notches that do NOT span full height) ---
        z_tool = D + 2.0
    
        left_tool = (
            cq.Workplane("XY")
            .box(inset, Ll, z_tool, centered=True)
            .translate((-W / 2.0 + inset / 2.0, 0.0, 0.0))
        )
        right_tool = (
            cq.Workplane("XY")
            .box(inset, Lr, z_tool, centered=True)
            .translate((W / 2.0 - inset / 2.0, 0.0, 0.0))
        )
    
        result = result.cut(left_tool).cut(right_tool)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        exp_vol2 = (W * H - inset * Ll - inset * Lr) * D
        print(f"[Step 2 - Cutouts] Using Lr={Lr:.3f}, Ll={Ll:.3f}, inset={inset:.3f}")
        print(f"[Step 2 - Cutouts] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} (expected {W:.2f} x {H:.2f} x {D:.2f})")
        print(f"[Step 2 - Cutouts] Volume: {vol2:.2f} (expected {exp_vol2:.2f})")
        print(f"[Step 2 - Cutouts] Faces: {result.faces().size()} (informational)")
        print(f"[Step 2 - Cutouts] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 0)")
        ok2 = (abs(bb2.xlen - W) < 1e-6 and abs(bb2.ylen - H) < 1e-6 and abs(bb2.zlen - D) < 1e-6)
        ok2v = abs(vol2 - exp_vol2) / exp_vol2 < 1e-9
        print(f"[Step 2 - Cutouts] {'PASS' if (ok2 and ok2v) else 'MISMATCH: bbox or volume unexpected'}")
    
        # --- Step 3: Final inspection ---
        com3 = cq.Shape.centerOfMass(result.val())
        print(f"[Step 3 - Final inspection] COM: ({com3.x:.3f}, {com3.y:.3f}, {com3.z:.3f}) (expect y~0, z~0, x>0)")
        print(f"[Step 3 - Final inspection] Vertical faces (#Z): {result.faces('#Z').size()} (informational)")
        print(f"[Step 3 - Final inspection] Planar faces (%Plane): {result.faces('%Plane').size()} (informational)")
        print(f"[Step 3 - Final inspection] {'PASS' if (abs(com3.y)<1e-6 and abs(com3.z)<1e-6 and com3.x>0) else 'MISMATCH: COM unexpected'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        bbF = result.val().BoundingBox()
        assert abs(bbF.xlen - W) < TOL, f"Overall X size: expected {W}, got {bbF.xlen}"
        assert abs(bbF.ylen - H) < TOL, f"Overall Y size: expected {H}, got {bbF.ylen}"
        assert abs(bbF.zlen - D) < TOL, f"Overall Z size: expected {D}, got {bbF.zlen}"
    
        volF = result.val().Volume()
        exp_volF = (W * H - inset * Ll - inset * Lr) * D
        assert abs(volF - exp_volF) / exp_volF < 1e-9, f"Volume: expected {exp_volF}, got {volF}"
    
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        assert abs(Ll - 3.0 * Lr) < 1e-9, f"Cutout ratio: expected Ll=3*Lr, got Ll={Ll}, Lr={Lr}"
        assert Ll < H and Lr < H, f"Cutout lengths must be less than H to preserve overall width: got Ll={Ll}, Lr={Lr}, H={H}"
    
        comF = cq.Shape.centerOfMass(result.val())
        assert abs(comF.y) < 1e-6, f"COM Y: expected ~0, got {comF.y}"
        assert abs(comF.z) < 1e-6, f"COM Z: expected ~0, got {comF.z}"
        assert comF.x > 0, f"COM X: expected >0 due to larger left cutout, got {comF.x}"
    
        # Points that should lie in the cutout voids
        assert not result.val().isInside((-W/2 + inset/2, 0.0, 0.0), tolerance=1e-6), "Left cutout void check failed"
        assert not result.val().isInside(( W/2 - inset/2, 0.0, 0.0), tolerance=1e-6), "Right cutout void check failed"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00999126/gpt_generated.stl')
