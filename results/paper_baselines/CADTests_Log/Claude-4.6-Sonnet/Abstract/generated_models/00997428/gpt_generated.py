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
        outer_radius = 20.0
        height = 40.0
        inner_radius = 17.0
        cut_depth = 35.0       # leaves 5mm base
        rod_radius = 2.0
        rod_length = 44.0      # slightly larger than diameter (40)
        rod_z = 37.0           # near the top of the cylinder
    
        # --- Step 1: Create outer cylinder ---
        bucket = cq.Workplane("XY").circle(outer_radius).extrude(height)
    
        # --- Debug: Step 1 ---
        bb = bucket.val().BoundingBox()
        vol = bucket.val().Volume()
        expected_vol = math.pi * outer_radius**2 * height
        face_count = bucket.faces().size()
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Outer Cylinder] Expected BBox: x={2*outer_radius:.2f}, y={2*outer_radius:.2f}, z={height:.2f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Outer Cylinder] Face count: {face_count} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Outer Cylinder] {'PASS' if abs(bb.xlen - 2*outer_radius) < 0.1 and abs(bb.zlen - height) < 0.1 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut inner hole (not all the way through) ---
        # Build a cutter cylinder: starts at z=height (top), goes down by cut_depth
        # So it occupies z from (height - cut_depth) to height
        # This leaves a base of thickness (height - cut_depth) = 5mm at the bottom
        cutter = (
            cq.Workplane("XY")
            .workplane(offset=height - cut_depth)   # start at z = height - cut_depth = 5
            .circle(inner_radius)
            .extrude(cut_depth)                      # goes up to z = height
        )
    
        # --- Debug: Step 2a - Cutter ---
        bb_c = cutter.val().BoundingBox()
        vol_c = cutter.val().Volume()
        expected_vol_c = math.pi * inner_radius**2 * cut_depth
        print(f"[Step 2a - Cutter] BoundingBox: x={bb_c.xlen:.2f}, y={bb_c.ylen:.2f}, z={bb_c.zlen:.2f}")
        print(f"[Step 2a - Cutter] zmin={bb_c.zmin:.2f}, zmax={bb_c.zmax:.2f}")
        print(f"[Step 2a - Cutter] Volume: {vol_c:.2f}, Expected: {expected_vol_c:.2f}")
        print(f"[Step 2a - Cutter] {'PASS' if abs(vol_c - expected_vol_c) < 1.0 and abs(bb_c.zmin - (height - cut_depth)) < 0.1 else 'MISMATCH: cutter wrong'}")
    
        bucket = bucket.cut(cutter)
    
        # --- Debug: Step 2b - After Cut ---
        bb2 = bucket.val().BoundingBox()
        vol2 = bucket.val().Volume()
        outer_vol = math.pi * outer_radius**2 * height
        inner_vol = math.pi * inner_radius**2 * cut_depth
        expected_vol2 = outer_vol - inner_vol
        face_count2 = bucket.faces().size()
        cyl_faces2 = bucket.faces("%Cylinder").size()
        print(f"[Step 2b - Inner Hole] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2b - Inner Hole] Volume: {vol2:.2f}, Expected: {expected_vol2:.2f}")
        print(f"[Step 2b - Inner Hole] Face count: {face_count2} (expected 5: outer cyl, inner cyl, top ring, inner bottom, outer bottom)")
        print(f"[Step 2b - Inner Hole] Cylindrical faces: {cyl_faces2} (expected 2: outer and inner)")
        print(f"[Step 2b - Inner Hole] {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Create the handle rod ---
        # Horizontal cylinder along X-axis, centered at (0, 0, rod_z)
        # Use YZ plane origin at (-rod_length/2, 0, rod_z), extrude along +X
        rod = (
            cq.Workplane("YZ", origin=(-rod_length/2, 0, rod_z))
            .circle(rod_radius)
            .extrude(rod_length)
        )
    
        # --- Debug: Step 3 ---
        bb3 = rod.val().BoundingBox()
        vol3 = rod.val().Volume()
        expected_vol3 = math.pi * rod_radius**2 * rod_length
        print(f"[Step 3 - Rod] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Rod] Expected BBox: x={rod_length:.2f}, y={2*rod_radius:.2f}, z={2*rod_radius:.2f}")
        print(f"[Step 3 - Rod] Volume: {vol3:.2f}, Expected: {expected_vol3:.2f}")
        print(f"[Step 3 - Rod] Rod center Z: {(bb3.zmin + bb3.zmax)/2:.2f}, Expected: {rod_z:.2f}")
        print(f"[Step 3 - Rod] Rod center X: {(bb3.xmin + bb3.xmax)/2:.2f}, Expected: 0.00")
        print(f"[Step 3 - Rod] {'PASS' if abs(bb3.xlen - rod_length) < 0.1 and abs((bb3.zmin+bb3.zmax)/2 - rod_z) < 0.1 else 'MISMATCH: rod dimensions wrong'}")
    
        # --- Step 4: Union the rod with the bucket ---
        result = bucket.union(rod)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        face_count4 = result.faces().size()
        cyl_faces4 = result.faces("%Cylinder").size()
        print(f"[Step 4 - Union] BoundingBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        print(f"[Step 4 - Union] Volume: {vol4:.2f}")
        print(f"[Step 4 - Union] Face count: {face_count4}")
        print(f"[Step 4 - Union] Cylindrical faces: {cyl_faces4}")
        print(f"[Step 4 - Union] X extent: {bb4.xlen:.2f} (expected ~{rod_length:.2f} since rod is wider than bucket)")
        print(f"[Step 4 - Union] Z extent: {bb4.zlen:.2f} (expected ~{height:.2f})")
        # Volume should be bucket_vol + rod_vol - overlap (rod passes through walls)
        bucket_vol_calc = math.pi * outer_radius**2 * height - math.pi * inner_radius**2 * cut_depth
        rod_vol_calc = math.pi * rod_radius**2 * rod_length
        print(f"[Step 4 - Union] Bucket vol: {bucket_vol_calc:.2f}, Rod vol: {rod_vol_calc:.2f}")
        print(f"[Step 4 - Union] Expected range: ({bucket_vol_calc:.2f}, {bucket_vol_calc + rod_vol_calc:.2f})")
        print(f"[Step 4 - Union] {'PASS' if bucket_vol_calc < vol4 < bucket_vol_calc + rod_vol_calc else 'MISMATCH: union volume out of range'}")
    
        # --- Final object verification ---
        TOL = 0.5
    
        bb_final = result.val().BoundingBox()
    
        # X extent: rod is longer than bucket diameter, so X = rod_length = 44
        assert abs(bb_final.xlen - rod_length) < TOL, \
            f"X extent: expected ~{rod_length:.2f} (rod length), got {bb_final.xlen:.2f}"
    
        # Y extent: bucket outer diameter = 40
        assert abs(bb_final.ylen - 2*outer_radius) < TOL, \
            f"Y extent: expected ~{2*outer_radius:.2f} (outer diameter), got {bb_final.ylen:.2f}"
    
        # Z extent: bucket height = 40
        assert abs(bb_final.zlen - height) < TOL, \
            f"Z extent: expected ~{height:.2f} (bucket height), got {bb_final.zlen:.2f}"
    
        # Bucket starts at z=0
        assert abs(bb_final.zmin) < TOL, \
            f"Bucket bottom should be near z=0, got zmin={bb_final.zmin:.2f}"
    
        # Bucket top at z=height
        assert abs(bb_final.zmax - height) < TOL, \
            f"Bucket top should be near z={height}, got zmax={bb_final.zmax:.2f}"
    
        # Volume: result must be greater than bucket alone and less than bucket + rod
        bucket_vol_final = math.pi * outer_radius**2 * height - math.pi * inner_radius**2 * cut_depth
        rod_vol_final = math.pi * rod_radius**2 * rod_length
        total_vol = result.val().Volume()
        assert total_vol > bucket_vol_final, \
            f"Volume should exceed bucket alone ({bucket_vol_final:.2f}), got {total_vol:.2f}"
        assert total_vol < bucket_vol_final + rod_vol_final, \
            f"Volume should be less than bucket+rod sum ({bucket_vol_final + rod_vol_final:.2f}), got {total_vol:.2f}"
    
        # At least 3 cylindrical faces: outer bucket wall, inner hole wall, rod surface
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 3, \
            f"Expected at least 3 cylindrical faces (outer, inner, rod), got {cyl_count}"
    
        # Rod passes through both sides: X extent matches rod_length
        assert abs(bb_final.xlen - rod_length) < TOL, \
            f"Rod length check: expected {rod_length:.2f}, got {bb_final.xlen:.2f}"
    
        # The hole doesn't go all the way through: check a point at the base center is inside solid
        base_center = cq.Vector(0, 0, 2.5)  # inside the 5mm base
        solid_shape = result.val()
        assert solid_shape.isInside(base_center), \
            f"Base center at z=2.5 should be inside solid (base not cut through)"
    
        # The hole exists: check a point inside the hollow region is NOT inside solid
        hollow_point = cq.Vector(0, 0, 30)  # inside the hollow (z=30, well within cut_depth from top)
        assert not solid_shape.isInside(hollow_point), \
            f"Point at z=30 (inside hollow) should NOT be inside solid"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997428/gpt_generated.stl')
