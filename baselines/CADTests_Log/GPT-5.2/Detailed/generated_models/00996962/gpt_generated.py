import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        L = 1.5
        W = 1.37143
        H = 0.078171
    
        slot_len_x = 0.085714
        slot_height_z = H
        slot_left_from_plate_left = 0.685714
    
        TOL = 1e-4
    
        # --- Step 1: Base rectangular plate ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        exp_vol1 = L * W * H
        print("[Step 1 - Base plate] BoundingBox:",
              f"xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f}",
              f"(expected {L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Base plate] Volume={solid1.Volume():.9f} (expected {exp_vol1:.9f})")
        print(f"[Step 1 - Base plate] Faces={result.faces().size()} (expected 6)")
        print("[Step 1 - Base plate]",
              "PASS" if (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL and abs(bb1.zlen - H) < TOL) else
              "MISMATCH: base plate dimensions")
    
        # --- Step 2: Slotted groove cut from the front profile (at +Y) through the plate thickness (along -Y) ---
        plate_xmin = -L / 2.0
        slot_left_x = plate_xmin + slot_left_from_plate_left
        slot_center_x = slot_left_x + slot_len_x / 2.0
    
        # Build a cutting solid: rectangle on XZ plane located at y=+W/2, then extrude along -Y by W
        cutter = (
            cq.Workplane("XZ", origin=(0, W/2.0, 0))
            .center(slot_center_x, 0)           # X, Z on XZ plane
            .rect(slot_len_x, slot_height_z)
            .extrude(-W)                         # extrude along negative Y to cut through the plate
        )
    
        # Perform the cut
        result = result.cut(cutter)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        slot_vol = slot_len_x * slot_height_z * W
        exp_vol2 = exp_vol1 - slot_vol
    
        print("[Step 2 - Slot cut] Slot positioning:",
              f"plate_xmin={plate_xmin:.6f}, slot_left_x={slot_left_x:.6f}, slot_center_x={slot_center_x:.6f}")
        print("[Step 2 - Slot cut] BoundingBox:",
              f"xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}",
              f"(expected unchanged {L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 2 - Slot cut] Volume={vol2:.9f} (expected {exp_vol2:.9f})")
        print(f"[Step 2 - Slot cut] Faces total={result.faces().size()}, planar={result.faces('%Plane').size()}, cylindrical={result.faces('%Cylinder').size()}")
        print("[Step 2 - Slot cut]",
              "PASS" if (abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W) < TOL and abs(bb2.zlen - H) < TOL) else
              "MISMATCH: overall dimensions changed unexpectedly")
    
        # --- Final object verification ---
        final = result
        solidf = final.val()
        bbf = solidf.BoundingBox()
        volf = solidf.Volume()
    
        assert abs(bbf.xlen - L) < TOL, f"Overall X length: expected {L}, got {bbf.xlen}"
        assert abs(bbf.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bbf.ylen}"
        assert abs(bbf.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bbf.zlen}"
    
        assert abs(volf - exp_vol2) / exp_vol2 < 0.02, f"Volume: expected ~{exp_vol2}, got {volf}"
    
        # Slot wall verification: find planar faces perpendicular to X and located near target X positions.
        target_left_wall_x = slot_left_x
        target_right_wall_x = slot_left_x + slot_len_x
    
        x_perp_faces = final.faces("#X").vals()
        x_face_xpos = [0.5 * (f.BoundingBox().xmin + f.BoundingBox().xmax) for f in x_perp_faces]
    
        def has_face_at(x_target: float, xs, tol: float) -> bool:
            return any(abs(x - x_target) < tol for x in xs)
    
        assert has_face_at(target_left_wall_x, x_face_xpos, 5e-4), (
            f"Slot left wall X: expected face at ~{target_left_wall_x}, got {sorted(x_face_xpos)}"
        )
        assert has_face_at(target_right_wall_x, x_face_xpos, 5e-4), (
            f"Slot right wall X: expected face at ~{target_right_wall_x}, got {sorted(x_face_xpos)}"
        )
    
        # Slot should create no cylindrical faces
        assert final.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {final.faces('%Cylinder').size()}"
        )
    
        # Solid count should be 1 (slot is internal cut, not splitting into separate bodies)
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00996962/gpt_generated.stl')
