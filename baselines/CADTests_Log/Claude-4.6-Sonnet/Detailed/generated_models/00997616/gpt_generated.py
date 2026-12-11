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
        rect_w = 1.30586
        rect_h = 0.616516
        total_h = 1.25576
        tri_h = total_h - rect_h  # 0.639244
        apex_x = rect_w / 2.0     # 0.65293
        apex_y = total_h           # 1.25576
    
        cut_base = 0.019678
        cut_height = 0.101205
    
        extrude_d = 0.023051
    
        # --- Step 1: Build the pentagon profile as a closed wire ---
        # Vertices of the profile (counterclockwise when viewed from +Z):
        # P0: (0, cut_height)
        # P1: (cut_base, 0)
        # P2: (rect_w - cut_base, 0)
        # P3: (rect_w, cut_height)
        # P4: (rect_w, rect_h)
        # P5: (apex_x, apex_y)
        # P6: (0, rect_h)
        # back to P0
    
        pts = [
            (0,                   cut_height),
            (cut_base,            0),
            (rect_w - cut_base,   0),
            (rect_w,              cut_height),
            (rect_w,              rect_h),
            (apex_x,              apex_y),
            (0,                   rect_h),
        ]
    
        profile = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .lineTo(pts[6][0], pts[6][1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.val()
        bb = wire.BoundingBox()
        print(f"[Step 1 - Profile wire] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Profile wire] Expected: x≈{rect_w:.5f}, y≈{total_h:.5f}, z≈0")
        print(f"[Step 1 - Profile wire] {'PASS' if abs(bb.xlen - rect_w) < 0.001 and abs(bb.ylen - total_h) < 0.001 else 'MISMATCH: profile dimensions wrong'}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(extrude_d)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Extrude] Expected: x≈{rect_w:.5f}, y≈{total_h:.5f}, z≈{extrude_d:.5f}")
        vol2 = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {vol2:.6f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()}")
        com2 = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Extrude] Center of mass: ({com2.x:.5f}, {com2.y:.5f}, {com2.z:.5f})")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb2.zlen - extrude_d) < 0.001 else 'MISMATCH: extrude height wrong'}")
    
        # --- Step 3: Rotate -90 degrees around Z-axis ---
        result = result.rotate((0, 0, 0), (0, 0, 1), -90)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        com3 = cq.Shape.centerOfMass(result.val())
        print(f"[Step 3 - Rotate -90Z] BoundingBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - Rotate -90Z] Center of mass: ({com3.x:.5f}, {com3.y:.5f}, {com3.z:.5f})")
        print(f"[Step 3 - Rotate -90Z] Expected bbox: x≈{total_h:.5f}, y≈{rect_w:.5f}, z≈{extrude_d:.5f}")
        print(f"[Step 3 - Rotate -90Z] {'PASS' if abs(bb3.xlen - total_h) < 0.01 and abs(bb3.ylen - rect_w) < 0.01 else 'MISMATCH: rotation dimensions wrong'}")
    
        # --- Step 4: Translate so center of mass is at (0.605354, -0.75, 0) ---
        target_cx = 0.605354
        target_cy = -0.75
        target_cz = 0.0
    
        tx = target_cx - com3.x
        ty = target_cy - com3.y
        tz = target_cz - com3.z
    
        print(f"[Step 4 - Translation vector] ({tx:.5f}, {ty:.5f}, {tz:.5f})")
    
        result = result.translate((tx, ty, tz))
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        com4 = cq.Shape.centerOfMass(result.val())
        print(f"[Step 4 - Translate] BoundingBox: xmin={bb4.xmin:.5f}, xmax={bb4.xmax:.5f}")
        print(f"[Step 4 - Translate] BoundingBox: ymin={bb4.ymin:.5f}, ymax={bb4.ymax:.5f}")
        print(f"[Step 4 - Translate] BoundingBox: zmin={bb4.zmin:.5f}, zmax={bb4.zmax:.5f}")
        print(f"[Step 4 - Translate] Center of mass: ({com4.x:.5f}, {com4.y:.5f}, {com4.z:.5f})")
        print(f"[Step 4 - Translate] Expected center: ({target_cx:.5f}, {target_cy:.5f}, {target_cz:.5f})")
        print(f"[Step 4 - Translate] {'PASS' if abs(com4.x - target_cx) < 0.01 and abs(com4.y - target_cy) < 0.01 else 'MISMATCH: center position wrong'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_f = result.val().BoundingBox()
    
        # Bounding box dimensions after rotation: x≈total_h, y≈rect_w, z≈extrude_d
        assert abs(bb_f.xlen - total_h) < TOL, f"X extent: expected {total_h:.5f}, got {bb_f.xlen:.5f}"
        assert abs(bb_f.ylen - rect_w) < TOL, f"Y extent: expected {rect_w:.5f}, got {bb_f.ylen:.5f}"
        assert abs(bb_f.zlen - extrude_d) < TOL, f"Z extent: expected {extrude_d:.5f}, got {bb_f.zlen:.5f}"
    
        # Center of mass position
        com_f = cq.Shape.centerOfMass(result.val())
        assert abs(com_f.x - target_cx) < TOL, f"CoM X: expected {target_cx:.5f}, got {com_f.x:.5f}"
        assert abs(com_f.y - target_cy) < TOL, f"CoM Y: expected {target_cy:.5f}, got {com_f.y:.5f}"
        assert abs(com_f.z - target_cz) < TOL, f"CoM Z: expected {target_cz:.5f}, got {com_f.z:.5f}"
    
        # Volume check: approximate area of profile * extrude_d
        rect_area = rect_w * rect_h
        tri_area = 0.5 * rect_w * tri_h
        corner_area = 2 * 0.5 * cut_base * cut_height
        expected_area = rect_area + tri_area - corner_area
        expected_vol = expected_area * extrude_d
        actual_vol = result.val().Volume()
        print(f"[Final] Expected volume: {expected_vol:.6f}, Actual: {actual_vol:.6f}")
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: pentagon profile has 7 edges → 7 side faces + 2 end faces = 9 total
        face_count = result.faces().size()
        print(f"[Final] Face count: {face_count} (expected 9)")
        assert face_count == 9, f"Face count: expected 9, got {face_count}"
    
        # Solid count
        solid_count = result.solids().size()
        assert solid_count == 1, f"Solid count: expected 1, got {solid_count}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997616/gpt_generated.stl')
