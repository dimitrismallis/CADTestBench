import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units: treating given "units" as CadQuery's default length units (mm unless otherwise configured).
        L = 0.75
        W = 0.4
        H = 0.2375
        hole_d = 0.11875
        hole_r = hole_d / 2.0
        TOL = 1e-4
    
        # --- Step 1: Sketch rectangle (2D) ---
        wp = cq.Workplane("XY").rect(L, W)
    
        # --- Debug: Step 1 ---
        print("[Step 1 - Rectangle sketch] Stack size:", wp.size(), "(expected: >=1 pending wire)")
        # Pending wires are not solids; avoid Volume() here.
        # We can still extrude a copy for inspection, but that would change the build.
        # Instead, report that this is a 2D profile stage.
        print("[Step 1 - Rectangle sketch] Faces selected:", wp.faces().size(), "(expected: 0 before extrude)")
        print("[Step 1 - Rectangle sketch] PASS" if wp.faces().size() == 0 else "[Step 1 - Rectangle sketch] MISMATCH: unexpected faces before extrude")
    
        # --- Step 2: Extrude to height H ---
        result = wp.extrude(H)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_step2 = L * W * H
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f} (expected: {L} x {W} x {H})")
        print(f"[Step 2 - Extrude] Volume: {vol:.9f} (expected: {expected_vol_step2:.9f})")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 6)")
        print("[Step 2 - Extrude] PASS" if (abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - H) < TOL) else "[Step 2 - Extrude] MISMATCH: dimensions not as expected")
    
        # --- Step 3: Centered through-hole, diameter hole_d ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol3 = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        expected_hole_vol = math.pi * (hole_r ** 2) * H
        expected_vol_step3 = expected_vol_step2 - expected_hole_vol
        print(f"[Step 3 - Hole] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f} (expected unchanged: {L} x {W} x {H})")
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 3 - Hole] Volume: {vol3:.9f} (expected: {expected_vol_step3:.9f})")
        print("[Step 3 - Hole] PASS" if (abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - H) < TOL and cyl_faces >= 1) else "[Step 3 - Hole] MISMATCH: bbox changed or hole missing")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        final_vol = result.val().Volume()
        final_cyl_faces = result.faces("%Cylinder").size()
    
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Hole presence: typically a single cylindrical face for a simple through hole in a block
        assert final_cyl_faces == 1, f"Cylindrical faces: expected 1 (one through-hole wall), got {final_cyl_faces}"
    
        # Volume check
        expected_final_vol = expected_vol_step2 - (math.pi * (hole_r ** 2) * H)
        rel_err = abs(final_vol - expected_final_vol) / expected_final_vol if expected_final_vol != 0 else 0.0
        assert rel_err < 0.01, f"Volume: expected {expected_final_vol}, got {final_vol} (rel err {rel_err:.4%})"
    
        # Sanity: center of bounding box should be at origin (since rect/box are centered by default)
        cbb = result.val().CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL, f"XY center: expected near (0,0), got ({cbb.x},{cbb.y})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670334/gpt_generated.stl')
