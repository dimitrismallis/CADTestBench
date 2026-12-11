import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units: "units" as given in prompt (CadQuery uses mm by default, but we treat as generic units)
        L = 0.1875   # length in X
        W = 0.1875   # width in Y
        H = 0.75     # extrusion height in Z
        pad = 0.014063  # wall thickness on each side
    
        inner_L = L - 2 * pad
        inner_W = W - 2 * pad
    
        # --- Step 1: Outer rectangular prism (pipe outer envelope) ---
        outer = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        bb1 = outer.val().BoundingBox()
        vol1 = outer.val().Volume()
        exp_vol1 = L * W * H
        print(f"[Step 1 - Outer box] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f} (expected {L} x {W} x {H})")
        print(f"[Step 1 - Outer box] Volume: {vol1:.9f} (expected {exp_vol1:.9f})")
        print(f"[Step 1 - Outer box] Faces: {outer.faces().size()} (expected 6)")
        print(f"[Step 1 - Outer box] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb1.xlen-L)<1e-6 and abs(bb1.ylen-W)<1e-6 and abs(bb1.zlen-H)<1e-6) else 'MISMATCH'}")
    
        # --- Step 2: Cut inner void to form rectangular pipe ---
        # Create inner cutter box and subtract it. Make it slightly taller to guarantee through cut.
        cutter = cq.Workplane("XY").box(inner_L, inner_W, H + 1e-3, centered=True)
        pipe = outer.cut(cutter)
    
        # --- Debug: Step 2 ---
        bb2 = pipe.val().BoundingBox()
        vol2 = pipe.val().Volume()
        exp_vol2 = (L * W - inner_L * inner_W) * H
        print(f"[Step 2 - Hollow cut] inner_L={inner_L:.6f}, inner_W={inner_W:.6f} (expected positive)")
        print(f"[Step 2 - Hollow cut] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f} (expected unchanged {L} x {W} x {H})")
        print(f"[Step 2 - Hollow cut] Volume: {vol2:.9f} (expected {exp_vol2:.9f})")
        print(f"[Step 2 - Hollow cut] Faces: {pipe.faces().size()} (expected 10: 6 outer + 4 inner walls)")
        print(f"[Step 2 - Hollow cut] Planar faces: {pipe.faces('%Plane').size()} (expected 10)")
        print(f"[Step 2 - Hollow cut] Cylindrical faces: {pipe.faces('%Cylinder').size()} (expected 0)")
        print(f"[Step 2 - Hollow cut] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb2.xlen-L)<1e-6 and abs(bb2.ylen-W)<1e-6 and abs(bb2.zlen-H)<1e-6 and inner_L>0 and inner_W>0) else 'MISMATCH'}")
    
        # --- Step 3: Rotate 90 degrees around X-axis ---
        # Rotation about the origin; angle positive rotates +Z toward +Y (right-hand rule about +X).
        result = pipe.rotate((0, 0, 0), (1, 0, 0), 90)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        # After rotation about X: X dimension stays L, Y dimension becomes former Z (H), Z dimension becomes former Y (W)
        print(f"[Step 3 - Rotate X 90] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f} (expected {L} x {H} x {W})")
        print(f"[Step 3 - Rotate X 90] Volume: {vol3:.9f} (expected unchanged {exp_vol2:.9f})")
        print(f"[Step 3 - Rotate X 90] Faces: {result.faces().size()} (expected 10)")
        print(f"[Step 3 - Rotate X 90] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb3.xlen-L)<1e-6 and abs(bb3.ylen-H)<1e-6 and abs(bb3.zlen-W)<1e-6) else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        bb = result.val().BoundingBox()
    
        # Overall dimensions after rotation
        assert abs(bb.xlen - L) < TOL, f"X length expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Y length expected {H} after rotation, got {bb.ylen}"
        assert abs(bb.zlen - W) < TOL, f"Z length expected {W} after rotation, got {bb.zlen}"
    
        # Sanity: inner dimensions should be positive and match padding definition
        assert inner_L > 0 and inner_W > 0, f"Inner dims must be positive, got inner_L={inner_L}, inner_W={inner_W}"
        assert abs((L - inner_L) / 2 - pad) < 1e-12, f"Padding mismatch in L: expected {pad}, got {(L-inner_L)/2}"
        assert abs((W - inner_W) / 2 - pad) < 1e-12, f"Padding mismatch in W: expected {pad}, got {(W-inner_W)/2}"
    
        # Face/type expectations for a simple rectangular tube
        assert result.faces("%Plane").size() == 10, f"Planar faces expected 10, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check vs analytical tube volume
        expected_vol = (L * W - inner_L * inner_W) * H
        actual_vol = result.val().Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else abs(actual_vol - expected_vol)
        assert rel_err < 1e-6, f"Volume expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Center of mass should remain at origin due to symmetry even after rotation about origin
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < 1e-9 and abs(com.y) < 1e-9 and abs(com.z) < 1e-9, f"COM expected near origin, got {com}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670256/gpt_generated.stl')
