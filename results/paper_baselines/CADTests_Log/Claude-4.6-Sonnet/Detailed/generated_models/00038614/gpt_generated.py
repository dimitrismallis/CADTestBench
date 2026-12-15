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
        outer_length = 1.5
        outer_width  = 1.5
        padding      = 0.17649
        height       = 0.00265
    
        inner_length = outer_length - 2 * padding  # 1.14702
        inner_width  = outer_width  - 2 * padding  # 1.14702
    
        print(f"[Params] outer={outer_length} x {outer_width}")
        print(f"[Params] inner={inner_length:.5f} x {inner_width:.5f}")
        print(f"[Params] height={height}")
    
        # --- Step 1: Create outer solid box (centered at origin by default) ---
        outer = cq.Workplane("XY").box(outer_length, outer_width, height)
    
        # --- Debug: Step 1 ---
        bb1 = outer.val().BoundingBox()
        vol1 = outer.val().Volume()
        expected_vol1 = outer_length * outer_width * height
        print(f"\n[Step 1 - Outer box] BBox: x={bb1.xlen:.5f}, y={bb1.ylen:.5f}, z={bb1.zlen:.5f}")
        print(f"[Step 1 - Outer box] BBox zmin={bb1.zmin:.5f}, zmax={bb1.zmax:.5f}")
        print(f"[Step 1 - Outer box] Volume: {vol1:.8f}, Expected: {expected_vol1:.8f}")
        print(f"[Step 1 - Outer box] Faces: {outer.faces().size()} (expected 6)")
        print(f"[Step 1 - Outer box] {'PASS' if abs(bb1.xlen - outer_length) < 1e-4 and abs(bb1.ylen - outer_width) < 1e-4 and abs(bb1.zlen - height) < 1e-4 else 'MISMATCH'}")
    
        # --- Step 2: Create inner box to subtract (also centered at origin) ---
        inner_box = cq.Workplane("XY").box(inner_length, inner_width, height)
    
        # --- Debug: Step 2 ---
        bb2 = inner_box.val().BoundingBox()
        vol2 = inner_box.val().Volume()
        expected_vol2 = inner_length * inner_width * height
        print(f"\n[Step 2 - Inner box] BBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Inner box] BBox zmin={bb2.zmin:.5f}, zmax={bb2.zmax:.5f}")
        print(f"[Step 2 - Inner box] Volume: {vol2:.8f}, Expected: {expected_vol2:.8f}")
        print(f"[Step 2 - Inner box] {'PASS' if abs(bb2.xlen - inner_length) < 1e-4 and abs(bb2.ylen - inner_width) < 1e-4 and abs(bb2.zlen - height) < 1e-4 else 'MISMATCH'}")
    
        # --- Step 3: Subtract inner box from outer box to create frame ---
        frame = outer.cut(inner_box)
    
        # --- Debug: Step 3 ---
        bb3 = frame.val().BoundingBox()
        vol3 = frame.val().Volume()
        outer_vol     = outer_length * outer_width * height
        inner_vol     = inner_length * inner_width * height
        expected_vol3 = outer_vol - inner_vol
        print(f"\n[Step 3 - Frame] BBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - Frame] BBox zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f}")
        print(f"[Step 3 - Frame] Expected BBox: {outer_length} x {outer_width} x {height}")
        print(f"[Step 3 - Frame] Volume: {vol3:.8f}, Expected: {expected_vol3:.8f}")
        print(f"[Step 3 - Frame] Faces: {frame.faces().size()} (expected 10)")
        print(f"[Step 3 - Frame] Planar faces: {frame.faces('%Plane').size()} (expected 10)")
        center3 = frame.val().CenterOfBoundBox()
        print(f"[Step 3 - Frame] BoundBox center: ({center3.x:.6f}, {center3.y:.6f}, {center3.z:.6f})")
        print(f"[Step 3 - Frame] Expected center: (0.0, 0.0, 0.0)  [box is centered at origin]")
        bbox_ok = abs(bb3.xlen - outer_length) < 1e-4 and abs(bb3.ylen - outer_width) < 1e-4 and abs(bb3.zlen - height) < 1e-4
        vol_ok  = abs(vol3 - expected_vol3) / expected_vol3 < 0.01
        face_ok = frame.faces().size() == 10
        print(f"[Step 3 - Frame] BBox  {'PASS' if bbox_ok else 'MISMATCH'}")
        print(f"[Step 3 - Frame] Vol   {'PASS' if vol_ok  else 'MISMATCH'}")
        print(f"[Step 3 - Frame] Faces {'PASS' if face_ok else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = frame.val().BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - outer_length) < TOL, \
            f"X length: expected {outer_length}, got {bb.xlen}"
        assert abs(bb.ylen - outer_width) < TOL, \
            f"Y width: expected {outer_width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb.zlen}"
    
        # Bounding box spans symmetrically about Z=0 (box is centered)
        assert abs(bb.zmin - (-height / 2.0)) < TOL, \
            f"Z min: expected {-height/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - (height / 2.0)) < TOL, \
            f"Z max: expected {height/2.0}, got {bb.zmax}"
    
        # Volume check
        expected_vol = outer_vol - inner_vol
        actual_vol   = frame.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.8f}, got {actual_vol:.8f}"
    
        # Face count: 10 for a square frame
        assert frame.faces().size() == 10, \
            f"Face count: expected 10, got {frame.faces().size()}"
    
        # All faces should be planar (no curved surfaces)
        assert frame.faces("%Plane").size() == 10, \
            f"Planar face count: expected 10, got {frame.faces('%Plane').size()}"
    
        # Center of frame hole should be OUTSIDE the solid
        center_point = (0.0, 0.0, 0.0)  # center of hole at Z=0 (mid-height)
        solid_shape  = frame.val()
        assert not solid_shape.isInside(center_point), \
            f"Center {center_point} should be outside (hole), but isInside=True"
    
        # A point in the frame wall should be INSIDE
        wall_x = outer_length / 2.0 - padding / 2.0
        wall_point = (wall_x, 0.0, 0.0)
        assert solid_shape.isInside(wall_point), \
            f"Wall point {wall_point} should be inside the frame, but isInside=False"
    
        # Symmetry: bounding box center at (0, 0, 0) — box is centered at origin
        center = solid_shape.CenterOfBoundBox()
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y}"
        assert abs(center.z) < TOL, f"Center Z: expected 0, got {center.z}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return frame
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00038614/gpt_generated.stl')
