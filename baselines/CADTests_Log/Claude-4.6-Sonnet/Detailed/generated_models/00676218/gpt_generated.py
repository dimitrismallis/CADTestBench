import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base_size = 1.5
        height = 0.023438
        margin = 0.05625
        top_size = base_size - 2 * margin  # 1.3875
    
        print(f"[Params] base_size={base_size}, top_size={top_size:.6f}, height={height}, margin={margin}")
        print(f"[Params] top_size expected: {1.5 - 2*0.05625:.6f}")
    
        # --- Step 1: Base square extruded ---
        base = cq.Workplane("XY").rect(base_size, base_size).extrude(height)
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = base_size * base_size * height
        print(f"[Step 1 - Base] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Base] Expected:    x={base_size}, y={base_size}, z={height}")
        print(f"[Step 1 - Base] Volume: {vol1:.8f}, Expected: {expected_vol1:.8f}")
        print(f"[Step 1 - Base] Faces: {base.faces().size()} (expected 6 for a box)")
        print(f"[Step 1 - Base] {'PASS' if abs(bb1.xlen - base_size) < 0.001 and abs(bb1.ylen - base_size) < 0.001 and abs(bb1.zlen - height) < 0.001 else 'MISMATCH: base dimensions wrong'}")
    
        # --- Step 2: Top square (smaller), placed on top of base ---
        # The top square is centered at same XY, starts at Z = height
        top = (
            cq.Workplane("XY")
            .workplane(offset=height)  # start at top of base
            .rect(top_size, top_size)
            .extrude(height)
        )
    
        # --- Debug: Step 2 (top alone) ---
        bb2 = top.val().BoundingBox()
        vol2 = top.val().Volume()
        expected_vol2 = top_size * top_size * height
        print(f"[Step 2 - Top] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Top] Expected:    x={top_size:.6f}, y={top_size:.6f}, z={height}")
        print(f"[Step 2 - Top] Volume: {vol2:.8f}, Expected: {expected_vol2:.8f}")
        print(f"[Step 2 - Top] zmin={bb2.zmin:.6f} (expected {height:.6f}), zmax={bb2.zmax:.6f} (expected {2*height:.6f})")
        print(f"[Step 2 - Top] Faces: {top.faces().size()} (expected 6 for a box)")
        print(f"[Step 2 - Top] {'PASS' if abs(bb2.xlen - top_size) < 0.001 and abs(bb2.ylen - top_size) < 0.001 and abs(bb2.zlen - height) < 0.001 else 'MISMATCH: top dimensions wrong'}")
    
        # --- Step 3: Union the two solids ---
        result = base.union(top)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_vol1 + expected_vol2
        total_height = 2 * height
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Union] Expected:    x={base_size}, y={base_size}, z={total_height:.6f}")
        print(f"[Step 3 - Union] Volume: {vol3:.8f}, Expected: {expected_vol3:.8f}")
        print(f"[Step 3 - Union] zmin={bb3.zmin:.6f} (expected 0), zmax={bb3.zmax:.6f} (expected {total_height:.6f})")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        # Two stacked boxes sharing no faces: bottom box has 6 faces, top box adds 5 new faces
        # (top face, 4 side faces) but the bottom face of top box is interior, 
        # plus 4 "step" faces from the ledge of the base box
        # Expected: 6 (base) + 5 (top sides + top face) + 4 (ledge) - 1 (shared bottom of top) = ~14 faces
        print(f"[Step 3 - Union] {'PASS' if abs(bb3.xlen - base_size) < 0.001 and abs(bb3.ylen - base_size) < 0.001 and abs(bb3.zlen - total_height) < 0.001 else 'MISMATCH: union dimensions wrong'}")
        print(f"[Step 3 - Union] Volume check: {'PASS' if abs(vol3 - expected_vol3) / expected_vol3 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        total_height = 2 * height
        expected_vol = (base_size * base_size * height) + (top_size * top_size * height)
    
        # Bounding box checks
        assert abs(bb.xlen - base_size) < TOL, f"X extent: expected {base_size}, got {bb.xlen}"
        assert abs(bb.ylen - base_size) < TOL, f"Y extent: expected {base_size}, got {bb.ylen}"
        assert abs(bb.zlen - total_height) < TOL, f"Z extent: expected {total_height:.6f}, got {bb.zlen:.6f}"
    
        # Z position checks
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - total_height) < TOL, f"zmax: expected {total_height:.6f}, got {bb.zmax:.6f}"
    
        # XY centering (centered at origin)
        assert abs(bb.xmin - (-base_size / 2)) < TOL, f"xmin: expected {-base_size/2}, got {bb.xmin}"
        assert abs(bb.xmax - (base_size / 2)) < TOL, f"xmax: expected {base_size/2}, got {bb.xmax}"
        assert abs(bb.ymin - (-base_size / 2)) < TOL, f"ymin: expected {-base_size/2}, got {bb.ymin}"
        assert abs(bb.ymax - (base_size / 2)) < TOL, f"ymax: expected {base_size/2}, got {bb.ymax}"
    
        # Volume check
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.8f}, got {vol:.8f}"
    
        # The top solid should be smaller than the base (check via top_size < base_size)
        assert top_size < base_size, f"Top size {top_size} should be less than base size {base_size}"
    
        # Face count: union of two stacked boxes with a ledge
        # Bottom box: 6 faces; top box adds top face + 4 sides + 4 ledge faces = 9 more
        # Total expected: ~14 faces (may vary slightly with OCCT merging)
        face_count = result.faces().size()
        assert face_count >= 10, f"Face count too low: got {face_count}, expected at least 10"
        print(f"[Final] All assertions passed. Face count={face_count}, Volume={vol:.8f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00676218/gpt_generated.stl')
