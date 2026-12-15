import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_str(bb):
        return (f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} "
                f"(xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, "
                f"ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, "
                f"zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f})")
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given by prompt)
        cyl_d = 0.15
        cyl_r = cyl_d / 2.0
        cyl_h = 0.0375
    
        rect_L = 0.691425
        rect_W = 0.093715
        rect_H = 0.02625  # slightly less than cylinder height
    
        # Small overlap to ensure boolean union merges into one solid
        embed = 0.002
    
        # --- Step 1: Bulb cylinder ---
        result = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * (cyl_r**2) * cyl_h
        print("[Step 1 - Cylinder] BB:", _bb_str(bb1))
        print(f"[Step 1 - Cylinder] Expected BB approx: xlen=ylen={cyl_d:.6f}, zlen={cyl_h:.6f}")
        print(f"[Step 1 - Cylinder] Volume: {s1.Volume():.9f}, expected ~{expected_vol1:.9f}")
        print(f"[Step 1 - Cylinder] Faces: {result.faces().size()} (expected 3)")
        print("[Step 1 - Cylinder] " +
              ("PASS" if abs(bb1.xlen - cyl_d) < 1e-4 and abs(bb1.ylen - cyl_d) < 1e-4 and abs(bb1.zlen - cyl_h) < 1e-4
               else "MISMATCH: cylinder dims"))
    
        # --- Step 2: Add long rectangular stem (embedded slightly for a real merge) ---
        box_xmin = cyl_r - embed
        box_center_x = box_xmin + rect_L / 2.0
        box_center_z = cyl_h - rect_H / 2.0  # top flush with cylinder top
    
        stem = (
            cq.Workplane("XY")
            .center(box_center_x, 0.0)
            .box(rect_L, rect_W, rect_H, centered=True)
            .translate((0, 0, box_center_z))
        )
    
        result = result.union(stem)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_vol2_nominal = expected_vol1 + rect_L * rect_W * rect_H
        print("[Step 2 - Add stem] BB:", _bb_str(bb2))
        print(f"[Step 2 - Add stem] Volume: {vol2:.9f}, nominal (no-overlap) ~{expected_vol2_nominal:.9f}")
        print(f"[Step 2 - Add stem] Solids count (should be 1 if merged): {result.solids().size()}")
        print(f"[Step 2 - Add stem] Faces: {result.faces().size()}")
        print(f"[Step 2 - Add stem] Cylindrical faces: {result.faces('%Cylinder').size()} (expected >=1)")
        expected_xlen2 = (cyl_r + rect_L - embed) - (-cyl_r)
        print("[Step 2 - Add stem] " +
              ("PASS" if abs(bb2.xlen - expected_xlen2) < 5e-4 and abs(bb2.zlen - cyl_h) < 5e-4
               else "MISMATCH: combined dims after stem"))
    
        # --- Step 3: Rotate entire assembly for proper orientation ---
        result = result.rotate((0, 0, 0), (1, 0, 0), 90)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        print("[Step 3 - Rotate] BB:", _bb_str(bb3))
        print(f"[Step 3 - Rotate] Volume: {s3.Volume():.9f} (should match Step 2 volume {vol2:.9f})")
        print(f"[Step 3 - Rotate] Solids count: {result.solids().size()}")
        print("[Step 3 - Rotate] " +
              ("PASS" if abs(s3.Volume() - vol2) / max(vol2, 1e-12) < 1e-6 else "MISMATCH: volume changed after rotation"))
    
        # --- Final object verification ---
        TOL = 8e-4
        final = result.val()
        bb = final.BoundingBox()
    
        expected_xlen = (cyl_r + rect_L - embed) - (-cyl_r)
        expected_ylen_mag = max(cyl_d, rect_W)
        expected_zlen_mag = cyl_h
    
        y_ok = abs(bb.ylen - expected_ylen_mag) < TOL or abs(bb.ylen - expected_zlen_mag) < TOL
        z_ok = abs(bb.zlen - expected_zlen_mag) < TOL or abs(bb.zlen - expected_ylen_mag) < TOL
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"X length: expected {expected_xlen}, got {bb.xlen}"
        assert y_ok, f"Y length: expected {expected_ylen_mag} or {expected_zlen_mag}, got {bb.ylen}"
        assert z_ok, f"Z length: expected {expected_zlen_mag} or {expected_ylen_mag}, got {bb.zlen}"
    
        solids_n = result.solids().size()
        assert solids_n == 1, f"Solids: expected 1, got {solids_n}"
    
        # Volume should be slightly less than nominal sum because of overlap
        actual_vol = final.Volume()
        nominal = expected_vol1 + rect_L * rect_W * rect_H
        assert actual_vol < nominal, f"Volume: expected less than nominal sum {nominal}, got {actual_vol}"
        assert (nominal - actual_vol) / nominal < 0.10, (
            f"Volume overlap too large: nominal {nominal}, actual {actual_vol}"
        )
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >=1, got {cyl_faces}"
    
        # Center of mass should lie within the solid's bounding box extents (sanity check)
        com = cq.Shape.centerOfMass(final)
        assert (bb.xmin - 1e-6) <= com.x <= (bb.xmax + 1e-6), f"COM.x out of bounds: {com.x} not in [{bb.xmin},{bb.xmax}]"
        assert (bb.ymin - 1e-6) <= com.y <= (bb.ymax + 1e-6), f"COM.y out of bounds: {com.y} not in [{bb.ymin},{bb.ymax}]"
        assert (bb.zmin - 1e-6) <= com.z <= (bb.zmax + 1e-6), f"COM.z out of bounds: {com.z} not in [{bb.zmin},{bb.zmax}]"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520699/gpt_generated.stl')
