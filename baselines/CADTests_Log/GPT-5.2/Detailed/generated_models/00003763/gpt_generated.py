import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_str(bb):
        return f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}, zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}"
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        H1 = 0.248985
        D1 = 0.192096
        R1 = D1 / 2.0
    
        H2 = 0.220645
        D2 = 0.13302
        R2 = D2 / 2.0
    
        H3 = 0.070261
        D3 = 0.250707
        R3 = D3 / 2.0
    
        Htot = 0.539891  # given total height
        Dh = 0.098666
        Rh = Dh / 2.0
    
        # --- Step 1: Base cylinder (Cylinder 1) ---
        # Place with base on XY plane (z=0) and extrude +Z for stacking.
        result = cq.Workplane("XY").circle(R1).extrude(H1)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        exp_vol1 = math.pi * (R1 ** 2) * H1
        print("[Step 1 - Cylinder 1] BB:", _bb_str(bb1))
        print(f"[Step 1 - Cylinder 1] Expected BB: xlen=ylen={D1:.6f}, zlen={H1:.6f}, zmin=0, zmax={H1:.6f}")
        print(f"[Step 1 - Cylinder 1] Volume: {vol1:.9f}, expected {exp_vol1:.9f}")
        print(f"[Step 1 - Cylinder 1] Faces: {result.faces().size()} (expected 3: top, bottom, lateral)")
        print(f"[Step 1 - Cylinder 1] Cyl faces: {result.faces('%Cylinder').size()} (expected 1)")
        print("[Step 1 - Cylinder 1] " +
              ("PASS" if (abs(bb1.zmin - 0.0) < 1e-6 and abs(bb1.zmax - H1) < 1e-6
                         and abs(bb1.xlen - D1) < 1e-6 and abs(vol1 - exp_vol1) / exp_vol1 < 1e-6)
               else "MISMATCH: dims/volume"))
    
        # --- Step 2: Middle cylinder (Cylinder 2) on top of cylinder 1 ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(R2).extrude(H2)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        exp_vol2 = exp_vol1 + math.pi * (R2 ** 2) * H2
        exp_z2 = H1 + H2
        exp_diam2 = max(D1, D2)
        print("[Step 2 - Cylinder 2 added] BB:", _bb_str(bb2))
        print(f"[Step 2 - Cylinder 2 added] Expected: zmax={exp_z2:.6f}, zlen={exp_z2:.6f}, max diameter={exp_diam2:.6f}")
        print(f"[Step 2 - Cylinder 2 added] Volume: {vol2:.9f}, expected {exp_vol2:.9f}")
        print(f"[Step 2 - Cylinder 2 added] Faces: {result.faces().size()} (expected 5)")
        print(f"[Step 2 - Cylinder 2 added] Cyl faces: {result.faces('%Cylinder').size()} (expected 2)")
        print("[Step 2 - Cylinder 2 added] " +
              ("PASS" if (abs(bb2.zmin - 0.0) < 1e-6 and abs(bb2.zmax - exp_z2) < 1e-6
                         and abs(bb2.xlen - exp_diam2) < 1e-6
                         and abs(vol2 - exp_vol2) / exp_vol2 < 1e-6)
               else "MISMATCH: dims/volume"))
    
        # --- Step 3: Top cylinder (Cylinder 3) on top of cylinder 2 ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(R3).extrude(H3)
        )
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        vol3 = s3.Volume()
        exp_vol3 = exp_vol2 + math.pi * (R3 ** 2) * H3
        exp_z3 = H1 + H2 + H3
        exp_diam3 = max(D1, D2, D3)  # should be D3
        print("[Step 3 - Cylinder 3 added] BB:", _bb_str(bb3))
        print(f"[Step 3 - Cylinder 3 added] Expected: zmax={exp_z3:.6f} (given Htot={Htot:.6f}), max diameter={exp_diam3:.6f}")
        print(f"[Step 3 - Cylinder 3 added] Volume: {vol3:.9f}, expected {exp_vol3:.9f}")
        print(f"[Step 3 - Cylinder 3 added] Faces: {result.faces().size()} (expected 7)")
        print(f"[Step 3 - Cylinder 3 added] Cyl faces: {result.faces('%Cylinder').size()} (expected 3)")
        print("[Step 3 - Cylinder 3 added] " +
              ("PASS" if (abs(bb3.zmin - 0.0) < 1e-6 and abs(bb3.zmax - exp_z3) < 1e-6
                         and abs(bb3.xlen - exp_diam3) < 1e-6
                         and abs(vol3 - exp_vol3) / exp_vol3 < 1e-6)
               else "MISMATCH: dims/volume"))
    
        # --- Step 4: Through hole (cut-out) through entire assembly ---
        # Cut from the top face through all (guaranteed to span full height).
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .hole(Dh)
        )
    
        # --- Debug: Step 4 ---
        s4 = result.val()
        bb4 = s4.BoundingBox()
        vol4 = s4.Volume()
        hole_vol = math.pi * (Rh ** 2) * exp_z3
        exp_vol4 = exp_vol3 - hole_vol
        print("[Step 4 - Through hole] BB:", _bb_str(bb4))
        print(f"[Step 4 - Through hole] Expected BB unchanged: max diameter={exp_diam3:.6f}, zmax={exp_z3:.6f}")
        print(f"[Step 4 - Through hole] Volume: {vol4:.9f}, expected {exp_vol4:.9f}")
        print(f"[Step 4 - Through hole] Cyl faces: {result.faces('%Cylinder').size()} (expected 4: 3 outer + 1 inner)")
        print(f"[Step 4 - Through hole] Circular edges: {result.edges('%Circle').size()} (expected >= 2)")
        print("[Step 4 - Through hole] " +
              ("PASS" if (abs(bb4.xlen - exp_diam3) < 1e-6 and abs(bb4.zmax - exp_z3) < 1e-6
                         and abs(vol4 - exp_vol4) / exp_vol4 < 1e-6)
               else "MISMATCH: dims/volume"))
    
        # --- Final object verification ---
        TOL = 1e-6
        rel_tol_vol = 1e-5  # slightly looser than geometric dims
    
        solid = result.val()
        bb = solid.BoundingBox()
        total_h = H1 + H2 + H3
    
        # Overall dimensions
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - total_h) < TOL, f"zmax: expected {total_h}, got {bb.zmax}"
        assert abs(bb.zlen - total_h) < TOL, f"height (zlen): expected {total_h}, got {bb.zlen}"
        assert abs(total_h - Htot) < 1e-6, f"Given total height mismatch: expected Htot={Htot}, computed {total_h}"
    
        assert abs(bb.xlen - D3) < TOL, f"max diameter (xlen): expected {D3}, got {bb.xlen}"
        assert abs(bb.ylen - D3) < TOL, f"max diameter (ylen): expected {D3}, got {bb.ylen}"
    
        # Face sanity: 3 outer cylindrical faces + 1 inner cylindrical face from hole
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 4, f"cylindrical faces: expected 4 (3 outer + 1 hole), got {cyl_face_count}"
    
        # Volume check
        expected_vol = (
            math.pi * (R1 ** 2) * H1
            + math.pi * (R2 ** 2) * H2
            + math.pi * (R3 ** 2) * H3
            - math.pi * (Rh ** 2) * total_h
        )
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / max(expected_vol, 1e-12) < rel_tol_vol, (
            f"volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Center of mass should be on axis (x=y=0) due to symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-7 and abs(com.y) < 1e-7, f"COM x/y: expected near 0, got ({com.x}, {com.y})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00003763/gpt_generated.stl')
