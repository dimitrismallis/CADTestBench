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
        length = 0.70588
        width  = 0.40809
        height = 0.22059
        fillet_r = 0.08
    
        # --- Step 1: Create the base box ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        print(f"[Step 1 - Box] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Box] Expected:    x={length:.5f}, y={width:.5f}, z={height:.5f}")
        print(f"[Step 1 - Box] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Box] Faces: {face_count} (expected: 6 for a plain box)")
        print(f"[Step 1 - Box] BBox X: {'PASS' if abs(bb.xlen - length) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Box] BBox Y: {'PASS' if abs(bb.ylen - width) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Box] BBox Z: {'PASS' if abs(bb.zlen - height) < 0.001 else 'MISMATCH'}")
    
        # --- Step 2: Fillet the vertical edges (parallel to Z) ---
        result = result.edges("|Z").fillet(fillet_r)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        # Correct removed volume: each corner removes a square-minus-quarter-circle prism
        # removed per corner = (r^2 - pi*r^2/4) * h = r^2*(1 - pi/4)*h
        # 4 corners total: removed = 4 * r^2 * (1 - pi/4) * h = (4 - pi) * r^2 * h
        removed_vol = (4 - math.pi) * fillet_r**2 * height
        expected_vol_filleted = expected_vol - removed_vol
        print(f"[Step 2 - Fillet] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Fillet] Expected bbox unchanged: x={length:.5f}, y={width:.5f}, z={height:.5f}")
        print(f"[Step 2 - Fillet] Volume: {vol2:.6f} (should be less than box: {expected_vol:.6f})")
        print(f"[Step 2 - Fillet] Expected filleted volume: {expected_vol_filleted:.6f}")
        print(f"[Step 2 - Fillet] Faces: {face_count2} (expected: 10 — 2 top/bottom + 4 flat sides + 4 fillet cylinders)")
        print(f"[Step 2 - Fillet] Cylindrical faces: {cyl_faces} (expected: 4 for 4 vertical edge fillets)")
        print(f"[Step 2 - Fillet] BBox X: {'PASS' if abs(bb2.xlen - length) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Fillet] BBox Y: {'PASS' if abs(bb2.ylen - width) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Fillet] BBox Z: {'PASS' if abs(bb2.zlen - height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Fillet] Volume reduced: {'PASS' if vol2 < expected_vol else 'MISMATCH'}")
        print(f"[Step 2 - Fillet] Volume match: {'PASS' if abs(vol2 - expected_vol_filleted)/expected_vol_filleted < 0.02 else 'MISMATCH'}")
        print(f"[Step 2 - Fillet] Cyl faces: {'PASS' if cyl_faces == 4 else 'MISMATCH'}")
    
        # --- Step 3: Translate so base is centered at origin (z=0) ---
        # Box is currently centered at z=0, so base is at z = -height/2
        # Move up by height/2 so base sits at z=0
        translate_z = height / 2.0
        result = result.translate((0, 0, translate_z))
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        print(f"[Step 3 - Translate] BoundingBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - Translate] zmin={bb3.zmin:.5f} (expected: ~0.0), zmax={bb3.zmax:.5f} (expected: ~{height:.5f})")
        print(f"[Step 3 - Translate] Volume: {vol3:.6f} (should match post-fillet: {vol2:.6f})")
        print(f"[Step 3 - Translate] Base at origin: {'PASS' if abs(bb3.zmin) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Translate] Top at height:  {'PASS' if abs(bb3.zmax - height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Translate] X centered:     {'PASS' if abs(bb3.xmin + bb3.xmax) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Translate] Y centered:     {'PASS' if abs(bb3.ymin + bb3.ymax) < 0.001 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box dimensions
        assert abs(bb3.xlen - length) < TOL, f"X length: expected {length}, got {bb3.xlen}"
        assert abs(bb3.ylen - width) < TOL, f"Y width: expected {width}, got {bb3.ylen}"
        assert abs(bb3.zlen - height) < TOL, f"Z height: expected {height}, got {bb3.zlen}"
    
        # Base at z=0 (centered at origin in XY)
        assert abs(bb3.zmin) < TOL, f"Base Z: expected 0.0, got {bb3.zmin}"
        assert abs(bb3.zmax - height) < TOL, f"Top Z: expected {height}, got {bb3.zmax}"
    
        # XY centered at origin
        assert abs(bb3.xmin + bb3.xmax) < TOL, f"X not centered: xmin={bb3.xmin}, xmax={bb3.xmax}"
        assert abs(bb3.ymin + bb3.ymax) < TOL, f"Y not centered: ymin={bb3.ymin}, ymax={bb3.ymax}"
    
        # Cylindrical faces from vertical edge fillets
        cyl_faces_final = result.faces("%Cylinder").size()
        assert cyl_faces_final == 4, f"Cylindrical faces: expected 4, got {cyl_faces_final}"
    
        # Volume: should be less than solid box (fillets remove material)
        solid_vol = length * width * height
        assert vol3 < solid_vol, f"Volume should be less than solid box ({solid_vol:.6f}), got {vol3:.6f}"
    
        # Volume: fillet removes 4 corner square-minus-quarter-circle prisms
        # Each corner: removed = r^2*(1 - pi/4)*h
        # 4 corners: removed = (4 - pi) * r^2 * h
        removed_vol_final = (4 - math.pi) * fillet_r**2 * height
        expected_vol_final = solid_vol - removed_vol_final
        print(f"[Final] Expected filleted volume: {expected_vol_final:.6f}, actual: {vol3:.6f}")
        assert abs(vol3 - expected_vol_final) / expected_vol_final < 0.02, \
            f"Volume mismatch: expected ~{expected_vol_final:.6f}, got {vol3:.6f}"
    
        # Face count: 2 flat top/bottom + 4 flat sides + 4 cylindrical fillets = 10
        total_faces = result.faces().size()
        assert total_faces == 10, f"Total faces: expected 10, got {total_faces}"
    
        return result
    
    final_result = create_cad()
    print("\nAll assertions passed!")
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00004154/gpt_generated.stl')
