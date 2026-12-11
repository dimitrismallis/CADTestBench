import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Create rectangle on XY plane ---
        result = cq.Workplane("XY").rect(0.42, 0.75)
    
        # --- Debug: Step 1 ---
        stack_size = result.size()
        print(f"[Step 1 - Rectangle] Stack size: {stack_size} (expected: 1 wire)")
        wire = result.val()
        bb = wire.BoundingBox()
        print(f"[Step 1 - Rectangle] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Rectangle] Expected: x=0.42, y=0.75, z=0.0")
        print(f"[Step 1 - Rectangle] {'PASS' if abs(bb.xlen - 0.42) < 0.001 and abs(bb.ylen - 0.75) < 0.001 else 'MISMATCH: rectangle dimensions wrong'}")
    
        # --- Step 2: Extrude the rectangle by 0.015 units ---
        result = result.extrude(0.015)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected: x=0.42, y=0.75, z=0.015")
        volume = result.val().Volume()
        expected_vol = 0.42 * 0.75 * 0.015
        print(f"[Step 2 - Extrude] Volume: {volume:.6f} (expected: {expected_vol:.6f})")
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 6 for a box)")
        print(f"[Step 2 - Extrude] Z min: {bb.zmin:.6f}, Z max: {bb.zmax:.6f}")
        x_pass = abs(bb.xlen - 0.42) < 0.001
        y_pass = abs(bb.ylen - 0.75) < 0.001
        z_pass = abs(bb.zlen - 0.015) < 0.001
        vol_pass = abs(volume - expected_vol) / expected_vol < 0.01
        print(f"[Step 2 - Extrude] X: {'PASS' if x_pass else 'MISMATCH'}, Y: {'PASS' if y_pass else 'MISMATCH'}, Z: {'PASS' if z_pass else 'MISMATCH'}, Vol: {'PASS' if vol_pass else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - 0.42) < TOL, f"X dimension: expected 0.42, got {bb.xlen:.6f}"
        assert abs(bb.ylen - 0.75) < TOL, f"Y dimension: expected 0.75, got {bb.ylen:.6f}"
        assert abs(bb.zlen - 0.015) < TOL, f"Z dimension: expected 0.015, got {bb.zlen:.6f}"
    
        # Volume check
        expected_vol = 0.42 * 0.75 * 0.015
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: a simple extruded rectangle = box = 6 faces
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # Top and bottom faces exist (planar faces parallel to XY)
        top_faces = result.faces(">Z").size()
        bot_faces = result.faces("<Z").size()
        assert top_faces == 1, f"Top face count: expected 1, got {top_faces}"
        assert bot_faces == 1, f"Bottom face count: expected 1, got {bot_faces}"
    
        # All faces should be planar (no cylinders)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 6, f"Planar face count: expected 6, got {planar_faces}"
    
        # Solid count
        assert result.solids().size() == 1, \
            f"Solid count: expected 1, got {result.solids().size()}"
    
        # Z extents: extrude goes from Z=0 upward to Z=0.015
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - 0.015) < TOL, f"Z max: expected 0.015, got {bb.zmax:.6f}"
    
        # X and Y extents: rect is centered, so ±0.21 in X, ±0.375 in Y
        assert abs(bb.xmin - (-0.21)) < TOL, f"X min: expected -0.21, got {bb.xmin:.6f}"
        assert abs(bb.xmax - 0.21) < TOL, f"X max: expected 0.21, got {bb.xmax:.6f}"
        assert abs(bb.ymin - (-0.375)) < TOL, f"Y min: expected -0.375, got {bb.ymin:.6f}"
        assert abs(bb.ymax - 0.375) < TOL, f"Y max: expected 0.375, got {bb.ymax:.6f}"
    
        print("[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00006013/gpt_generated.stl')
