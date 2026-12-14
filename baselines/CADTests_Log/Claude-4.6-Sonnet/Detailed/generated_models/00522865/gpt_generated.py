import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-3
    
        # --- Parameters ---
        base_l, base_w, base_h = 1.5, 1.2, 0.147638
        hollow_l, hollow_w, hollow_d = 0.975, 0.675, 0.11811
        rect2_l, rect2_w, rect2_h = 1.25274, 0.982742, 0.041339
        rect3_l, rect3_w, rect3_h = 0.059055, 0.11811, 0.088583
        dist_from_end = 0.390573    # from end of second rect to near face of third rect
        dist_from_side = 0.314204   # from side of second rect to near face of third rect
    
        # --- Step 1: Base rectangle centered at origin ---
        base = cq.Workplane("XY").box(base_l, base_w, base_h)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = base_l * base_w * base_h
        print(f"[Step 1 - Base] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Base] {'PASS' if abs(vol - expected_vol) < TOL else 'MISMATCH: base volume wrong'}")
    
        # --- Step 2: Cut hollow from center of base ---
        # The hollow is cut from the top, depth = 0.11811
        # Base is centered at z=0: top at +base_h/2, bottom at -base_h/2
        # Hollow bottom at: base_h/2 - hollow_d = 0.073819 - 0.11811 = -0.044291
        # Use a cutter box positioned correctly
        hollow_top_z = base_h / 2          # top of hollow = top of base
        hollow_bot_z = base_h / 2 - hollow_d  # bottom of hollow
        hollow_center_z = (hollow_top_z + hollow_bot_z) / 2
    
        cutter = cq.Workplane("XY").box(hollow_l, hollow_w, hollow_d).translate((0, 0, hollow_center_z))
        base = base.cut(cutter)
    
        # --- Debug: Step 2 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        solid_vol = base_l * base_w * base_h
        hollow_vol = hollow_l * hollow_w * hollow_d
        expected_vol = solid_vol - hollow_vol
        print(f"[Step 2 - Hollow] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Hollow] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 2 - Hollow] Faces: {base.faces().size()}")
        print(f"[Step 2 - Hollow] {'PASS' if abs(vol - expected_vol) < TOL else 'MISMATCH: hollow volume wrong'}")
    
        # --- Step 3: Second rectangle on top of base, centered ---
        # Base top is at z = base_h/2
        # Second rect sits on top: bottom at z = base_h/2, center at z = base_h/2 + rect2_h/2
        rect2_z_center = base_h / 2 + rect2_h / 2
        rect2 = cq.Workplane("XY").box(rect2_l, rect2_w, rect2_h).translate((0, 0, rect2_z_center))
    
        # --- Debug: Step 3 ---
        bb = rect2.val().BoundingBox()
        vol = rect2.val().Volume()
        expected_vol = rect2_l * rect2_w * rect2_h
        print(f"[Step 3 - Rect2] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - Rect2] Z range: [{bb.zmin:.6f}, {bb.zmax:.6f}]")
        print(f"[Step 3 - Rect2] Expected Z range: [{base_h/2:.6f}, {base_h/2 + rect2_h:.6f}]")
        print(f"[Step 3 - Rect2] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 3 - Rect2] {'PASS' if abs(vol - expected_vol) < TOL else 'MISMATCH: rect2 volume wrong'}")
    
        # --- Step 4: Third rectangle on top of second rectangle ---
        # Second rect top is at z = base_h/2 + rect2_h
        # Third rect bottom at z = base_h/2 + rect2_h, center at z = base_h/2 + rect2_h + rect3_h/2
        rect3_z_center = base_h / 2 + rect2_h + rect3_h / 2
    
        # Position of third rect center relative to second rect center (which is at x=0, y=0):
        # "from the end" = distance from end (in X direction) to near face of rect3
        # near face of rect3 in X: rect2_l/2 - dist_from_end
        # center of rect3 in X: rect2_l/2 - dist_from_end - rect3_l/2
        rect3_x = rect2_l / 2 - dist_from_end - rect3_l / 2
        # "from the side" = distance from side (in Y direction) to near face of rect3
        # near face of rect3 in Y: rect2_w/2 - dist_from_side
        # center of rect3 in Y: rect2_w/2 - dist_from_side - rect3_w/2
        rect3_y = rect2_w / 2 - dist_from_side - rect3_w / 2
    
        print(f"[Step 4 - Rect3 position] rect3_x={rect3_x:.6f}, rect3_y={rect3_y:.6f}, rect3_z={rect3_z_center:.6f}")
    
        rect3 = (
            cq.Workplane("XY")
            .box(rect3_l, rect3_w, rect3_h)
            .translate((rect3_x, rect3_y, rect3_z_center))
        )
    
        # --- Debug: Step 4 ---
        bb = rect3.val().BoundingBox()
        vol = rect3.val().Volume()
        expected_vol = rect3_l * rect3_w * rect3_h
        cx = (bb.xmin + bb.xmax) / 2
        cy = (bb.ymin + bb.ymax) / 2
        cz = (bb.zmin + bb.zmax) / 2
        print(f"[Step 4 - Rect3] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 4 - Rect3] Center: ({cx:.6f}, {cy:.6f}, {cz:.6f})")
        print(f"[Step 4 - Rect3] Expected center: ({rect3_x:.6f}, {rect3_y:.6f}, {rect3_z_center:.6f})")
        print(f"[Step 4 - Rect3] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 4 - Rect3] {'PASS' if abs(vol - expected_vol) < TOL else 'MISMATCH: rect3 volume wrong'}")
    
        # --- Step 5: Mirror rect3 to opposite side ---
        # Mirror about center of second rect (x=0, y=0): negate both x and y
        rect3_mirror = (
            cq.Workplane("XY")
            .box(rect3_l, rect3_w, rect3_h)
            .translate((-rect3_x, -rect3_y, rect3_z_center))
        )
    
        # --- Debug: Step 5 ---
        bb = rect3_mirror.val().BoundingBox()
        cx = (bb.xmin + bb.xmax) / 2
        cy = (bb.ymin + bb.ymax) / 2
        cz = (bb.zmin + bb.zmax) / 2
        print(f"[Step 5 - Rect3 Mirror] Center: ({cx:.6f}, {cy:.6f}, {cz:.6f})")
        print(f"[Step 5 - Rect3 Mirror] Expected center: ({-rect3_x:.6f}, {-rect3_y:.6f}, {rect3_z_center:.6f})")
        print(f"[Step 5 - Rect3 Mirror] {'PASS' if abs(cx - (-rect3_x)) < TOL and abs(cy - (-rect3_y)) < TOL else 'MISMATCH: mirror position wrong'}")
    
        # --- Step 6: Union all parts ---
        assembly = base.union(rect2).union(rect3).union(rect3_mirror)
    
        # --- Debug: Step 6 (before translate) ---
        bb = assembly.val().BoundingBox()
        vol_before = assembly.val().Volume()
        print(f"[Step 6 - Assembly before translate] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 6 - Assembly before translate] Z range: [{bb.zmin:.6f}, {bb.zmax:.6f}]")
        print(f"[Step 6 - Assembly before translate] Volume: {vol_before:.6f}")
    
        # Translate so base bottom is at z=0
        # Currently base bottom is at z = -base_h/2
        # Shift up by base_h/2
        translate_z = base_h / 2
        assembly = assembly.translate((0, 0, translate_z))
    
        # --- Debug: Step 6 (after translate) ---
        bb = assembly.val().BoundingBox()
        vol = assembly.val().Volume()
        expected_zmax = base_h + rect2_h + rect3_h
        print(f"[Step 6 - Assembly after translate] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 6 - Assembly after translate] Z range: [{bb.zmin:.6f}, {bb.zmax:.6f}]")
        print(f"[Step 6 - Assembly after translate] Expected Z range: [0.0, {expected_zmax:.6f}]")
        print(f"[Step 6 - Assembly after translate] Base bottom at z=0: {'PASS' if abs(bb.zmin) < TOL else 'MISMATCH'}")
        print(f"[Step 6 - Assembly after translate] Volume: {vol:.6f}")
    
        # --- Final object verification ---
        bb = assembly.val().BoundingBox()
        vol = assembly.val().Volume()
    
        # Overall bounding box X and Y (dominated by base)
        assert abs(bb.xlen - base_l) < TOL, f"Overall X: expected {base_l}, got {bb.xlen}"
        assert abs(bb.ylen - base_w) < TOL, f"Overall Y: expected {base_w}, got {bb.ylen}"
    
        # Z: base bottom at 0, top of rect3 at base_h + rect2_h + rect3_h
        expected_zmax = base_h + rect2_h + rect3_h
        assert abs(bb.zmin) < TOL, f"Z min should be 0 (base bottom), got {bb.zmin}"
        assert abs(bb.zmax - expected_zmax) < TOL, \
            f"Z max: expected {expected_zmax:.6f}, got {bb.zmax:.6f}"
    
        # Volume: base (with hollow) + rect2 + 2*rect3
        # No overlaps: rect2 sits exactly on top of base, rect3 sits on top of rect2
        base_vol = base_l * base_w * base_h - hollow_l * hollow_w * hollow_d
        r2_vol = rect2_l * rect2_w * rect2_h
        r3_vol = rect3_l * rect3_w * rect3_h
        expected_total_vol = base_vol + r2_vol + 2 * r3_vol
        print(f"[Final] Expected volume breakdown: base={base_vol:.6f}, rect2={r2_vol:.6f}, 2*rect3={2*r3_vol:.6f}, total={expected_total_vol:.6f}")
        assert abs(vol - expected_total_vol) / expected_total_vol < 0.02, \
            f"Volume: expected ~{expected_total_vol:.6f}, got {vol:.6f}"
    
        # Base bottom at z=0
        assert abs(bb.zmin) < TOL, f"Base bottom should be at z=0, got {bb.zmin}"
    
        # Check symmetry: rect3 and its mirror are symmetric about x=0, y=0
        # After translate, rect3 center z = rect3_z_center + translate_z
        r3_cz_final = rect3_z_center + translate_z
        pt1 = (rect3_x, rect3_y, r3_cz_final)
        pt2 = (-rect3_x, -rect3_y, r3_cz_final)
        assert assembly.val().isInside(pt1), \
            f"Point {pt1} should be inside assembly (rect3)"
        assert assembly.val().isInside(pt2), \
            f"Point {pt2} should be inside assembly (rect3 mirror)"
    
        # Check hollow: a point inside the hollow should NOT be inside the assembly
        # Hollow center after translate: (0, 0, hollow_center_z + translate_z)
        hollow_center_z_final = hollow_center_z + translate_z
        pt_hollow = (0.0, 0.0, hollow_center_z_final)
        assert not assembly.val().isInside(pt_hollow), \
            f"Point {pt_hollow} should be OUTSIDE assembly (inside hollow)"
    
        print(f"\n[Final Verification] All assertions PASSED")
        print(f"[Final Verification] BBox: {bb.xlen:.6f} x {bb.ylen:.6f} x {bb.zlen:.6f}")
        print(f"[Final Verification] Volume: {vol:.6f}")
        print(f"[Final Verification] Z range: [{bb.zmin:.6f}, {bb.zmax:.6f}]")
    
        return assembly
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00522865/gpt_generated.stl')
