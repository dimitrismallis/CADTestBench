import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_size = 1.5
        outer_fillet = 0.157235
        inner_size = 1.44759
        inner_fillet = 0.13103
        height = 0.655147
        half_height = height / 2.0
    
        # --- Step 1: Create outer solid ---
        # Build outer square with filleted corners, centered at z=0
        # (from -half_height to +half_height), then translate +half_height -> zmin=0
        outer_sketch = (
            cq.Sketch()
            .rect(outer_size, outer_size)
            .vertices()
            .fillet(outer_fillet)
        )
    
        outer_solid = (
            cq.Workplane(cq.Plane(origin=(0, 0, -half_height), normal=(0, 0, 1)))
            .placeSketch(outer_sketch)
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        bb = outer_solid.val().BoundingBox()
        vol = outer_solid.val().Volume()
        face_count = outer_solid.faces().size()
        print(f"[Step 1 - Outer extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Outer extrude] zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
        print(f"[Step 1 - Outer extrude] Volume: {vol:.6f}")
        print(f"[Step 1 - Outer extrude] Face count: {face_count}")
        print(f"[Step 1 - Outer extrude] BBox Z PASS: {'PASS' if abs(bb.zlen - height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Outer extrude] BBox X PASS: {'PASS' if abs(bb.xlen - outer_size) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Outer extrude] Z centered PASS: {'PASS' if abs(bb.zmin + half_height) < 0.01 and abs(bb.zmax - half_height) < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Create inner cavity solid (same height, same center) ---
        # Build inner square with filleted corners at same z range
        inner_sketch = (
            cq.Sketch()
            .rect(inner_size, inner_size)
            .vertices()
            .fillet(inner_fillet)
        )
    
        inner_solid = (
            cq.Workplane(cq.Plane(origin=(0, 0, -half_height), normal=(0, 0, 1)))
            .placeSketch(inner_sketch)
            .extrude(height)
        )
    
        # --- Debug: Step 2 ---
        bb_inner = inner_solid.val().BoundingBox()
        vol_inner = inner_solid.val().Volume()
        print(f"[Step 2 - Inner solid] BoundingBox: x={bb_inner.xlen:.6f}, y={bb_inner.ylen:.6f}, z={bb_inner.zlen:.6f}")
        print(f"[Step 2 - Inner solid] zmin={bb_inner.zmin:.6f}, zmax={bb_inner.zmax:.6f}")
        print(f"[Step 2 - Inner solid] Volume: {vol_inner:.6f}")
        print(f"[Step 2 - Inner solid] Inner smaller than outer: {'PASS' if vol_inner < vol else 'MISMATCH'}")
        print(f"[Step 2 - Inner solid] Inner size PASS: {'PASS' if abs(bb_inner.xlen - inner_size) < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Boolean cut - subtract inner from outer to create hollow mold ---
        result = outer_solid.cut(inner_solid)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        face_count3 = result.faces().size()
        cyl_faces3 = result.faces("%Cylinder").size()
        print(f"[Step 3 - Boolean cut] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Boolean cut] zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f}")
        print(f"[Step 3 - Boolean cut] Volume: {vol3:.6f}")
        print(f"[Step 3 - Boolean cut] Face count: {face_count3}")
        print(f"[Step 3 - Boolean cut] Cylindrical faces: {cyl_faces3}")
        print(f"[Step 3 - Boolean cut] Volume reduced: {'PASS' if vol3 < vol else 'MISMATCH - volume should be less after cut'}")
        print(f"[Step 3 - Boolean cut] BBox unchanged: {'PASS' if abs(bb3.xlen - outer_size) < 0.01 and abs(bb3.zlen - height) < 0.01 else 'MISMATCH'}")
    
        # --- Step 4: Translate vertically by +half_height -> zmin=0, zmax=height ---
        result = result.translate((0, 0, half_height))
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        print(f"[Step 4 - Translate] BoundingBox: x={bb4.xlen:.6f}, y={bb4.ylen:.6f}, z={bb4.zlen:.6f}")
        print(f"[Step 4 - Translate] zmin={bb4.zmin:.6f}, zmax={bb4.zmax:.6f}")
        print(f"[Step 4 - Translate] Expected: zmin≈0.000000, zmax≈{height:.6f}")
        print(f"[Step 4 - Translate] Volume: {vol4:.6f}")
        print(f"[Step 4 - Translate] Volume preserved: {'PASS' if abs(vol4 - vol3) < 0.0001 else 'MISMATCH'}")
        print(f"[Step 4 - Translate] Z range PASS: {'PASS' if abs(bb4.zmin) < 0.01 and abs(bb4.zmax - height) < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        bb_final = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_final.xlen - outer_size) < TOL, \
            f"X extent: expected {outer_size}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - outer_size) < TOL, \
            f"Y extent: expected {outer_size}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - height) < TOL, \
            f"Z extent: expected {height}, got {bb_final.zlen}"
    
        # Z position: should start at ~0 and end at ~height
        assert abs(bb_final.zmin) < TOL, \
            f"Z min: expected ~0, got {bb_final.zmin}"
        assert abs(bb_final.zmax - height) < TOL, \
            f"Z max: expected ~{height}, got {bb_final.zmax}"
    
        # Volume checks
        outer_vol_approx = outer_size * outer_size * height
        vol_final = result.val().Volume()
        print(f"[Final] Approximate outer solid volume (rect): {outer_vol_approx:.6f}")
        print(f"[Final] Actual volume: {vol_final:.6f}")
    
        # Volume should be much less than solid outer volume (hollow mold)
        assert vol_final < outer_vol_approx, \
            f"Volume should be less than solid outer: {vol_final} vs {outer_vol_approx}"
        # Volume should be positive
        assert vol_final > 0.001, \
            f"Volume too small: {vol_final}"
        # Volume should be significantly less (inner cavity removes most material)
        inner_vol_approx = inner_size * inner_size * height
        wall_vol_approx = outer_vol_approx - inner_vol_approx
        print(f"[Final] Approximate wall volume: {wall_vol_approx:.6f}")
        # Actual volume should be close to wall volume approximation (within 20%)
        assert abs(vol_final - wall_vol_approx) < 0.2 * wall_vol_approx + 0.01, \
            f"Volume {vol_final:.6f} too far from expected wall volume {wall_vol_approx:.6f}"
    
        # Face count: hollow object with rounded corners should have many faces
        face_count_final = result.faces().size()
        assert face_count_final > 6, \
            f"Face count should be > 6 for hollow rounded object, got {face_count_final}"
    
        # Should have cylindrical faces from the fillets (at least 4 outer + 4 inner)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 4, \
            f"Should have at least 4 cylindrical faces from fillets, got {cyl_count}"
    
        # Hollow check: cavity center should be outside solid, wall point inside
        solid_shape = result.val()
        wall_point = cq.Vector(outer_size / 2 - 0.005, 0, half_height)
        cavity_point = cq.Vector(0, 0, half_height)
        print(f"[Final] Wall point {(wall_point.x, wall_point.y, wall_point.z)} isInside: {solid_shape.isInside(wall_point)}")
        print(f"[Final] Cavity point {(cavity_point.x, cavity_point.y, cavity_point.z)} isInside: {solid_shape.isInside(cavity_point)}")
    
        assert solid_shape.isInside(wall_point), \
            f"Wall point should be inside the solid"
        assert not solid_shape.isInside(cavity_point), \
            f"Cavity center should NOT be inside the solid (it's hollow)"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997753/gpt_generated.stl')
