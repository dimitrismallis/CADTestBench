import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        height = 0.75
        outer_diameter = 0.533654
        outer_radius = outer_diameter / 2.0          # 0.266827
        wall_thickness = 0.017308
        inner_radius = outer_radius - wall_thickness  # 0.249519
    
        small_hole_diameter = 0.090144
        small_hole_radius = small_hole_diameter / 2.0  # 0.045072
        small_hole_depth = 0.034616
    
        # Bottom disk thickness = wall_thickness for consistency
        bottom_thickness = wall_thickness  # 0.017308
    
        print(f"[Params] outer_radius={outer_radius:.6f}, inner_radius={inner_radius:.6f}")
        print(f"[Params] height={height}, wall_thickness={wall_thickness}")
        print(f"[Params] small_hole_radius={small_hole_radius:.6f}, small_hole_depth={small_hole_depth}")
        print(f"[Params] bottom_thickness={bottom_thickness}")
    
        # --- Step 1: Create the hollow cylinder (annular tube) ---
        # Build as outer cylinder minus inner cylinder
        # The hollow cylinder sits from z=bottom_thickness to z=bottom_thickness+height
        # But let's build it centered first, then we'll union with bottom disk
    
        # Annular cross-section: outer circle minus inner circle, extruded height
        # Place the hollow cylinder from z=bottom_thickness to z=bottom_thickness+height
        hollow_cyl = (
            cq.Workplane("XY")
            .workplane(offset=bottom_thickness)
            .circle(outer_radius)
            .circle(inner_radius)
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = hollow_cyl.val().BoundingBox()
        print(f"[Step 1 - Hollow Cylinder] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Hollow Cylinder] Expected: x~{outer_diameter:.6f}, y~{outer_diameter:.6f}, z~{height:.6f}")
        vol1 = hollow_cyl.val().Volume()
        expected_vol1 = math.pi * (outer_radius**2 - inner_radius**2) * height
        print(f"[Step 1 - Hollow Cylinder] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Hollow Cylinder] {'PASS' if abs(vol1 - expected_vol1) / expected_vol1 < 0.01 else 'MISMATCH: volume wrong'}")
        print(f"[Step 1 - Hollow Cylinder] Faces: {hollow_cyl.faces().size()}")
    
        # --- Step 2: Create the bottom disk ---
        # Solid disk at z=0 to z=bottom_thickness
        bottom_disk = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(bottom_thickness)
        )
    
        # --- Debug: Step 2 ---
        bb2 = bottom_disk.val().BoundingBox()
        print(f"[Step 2 - Bottom Disk] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        vol2 = bottom_disk.val().Volume()
        expected_vol2 = math.pi * outer_radius**2 * bottom_thickness
        print(f"[Step 2 - Bottom Disk] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Bottom Disk] {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Union hollow cylinder with bottom disk ---
        result = hollow_cyl.union(bottom_disk)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        total_z = bottom_thickness + height
        print(f"[Step 3 - Union] Expected z: {total_z:.6f}")
        vol3 = result.val().Volume()
        expected_vol3 = expected_vol1 + expected_vol2
        print(f"[Step 3 - Union] Volume: {vol3:.6f}, Expected: {expected_vol3:.6f}")
        print(f"[Step 3 - Union] {'PASS' if abs(vol3 - expected_vol3) / expected_vol3 < 0.01 else 'MISMATCH: volume wrong'}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
    
        # --- Step 4: Cut small blind hole in center of bottom ---
        # The hole goes from the bottom face (z=0) upward, depth=small_hole_depth
        # We cut from the bottom face (z=0) going into the bottom disk
        result = (
            result
            .faces("<Z")
            .workplane()
            .hole(small_hole_diameter, small_hole_depth)
        )
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        print(f"[Step 4 - Small Hole] BoundingBox: x={bb4.xlen:.6f}, y={bb4.ylen:.6f}, z={bb4.zlen:.6f}")
        vol4 = result.val().Volume()
        hole_vol = math.pi * small_hole_radius**2 * small_hole_depth
        expected_vol4 = expected_vol3 - hole_vol
        print(f"[Step 4 - Small Hole] Volume: {vol4:.6f}, Expected: {expected_vol4:.6f}")
        print(f"[Step 4 - Small Hole] {'PASS' if abs(vol4 - expected_vol4) / expected_vol4 < 0.01 else 'MISMATCH: volume wrong'}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 4 - Small Hole] Cylindrical faces: {cyl_faces} (expected >= 3: outer, inner, small hole)")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - outer_diameter) < TOL, \
            f"X extent: expected {outer_diameter:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - outer_diameter) < TOL, \
            f"Y extent: expected {outer_diameter:.6f}, got {bb.ylen:.6f}"
        total_height = height + bottom_thickness
        assert abs(bb.zlen - total_height) < TOL, \
            f"Z extent: expected {total_height:.6f}, got {bb.zlen:.6f}"
    
        # Volume check
        vol_final = result.val().Volume()
        hole_vol = math.pi * small_hole_radius**2 * small_hole_depth
        expected_vol_final = (
            math.pi * (outer_radius**2 - inner_radius**2) * height
            + math.pi * outer_radius**2 * bottom_thickness
            - hole_vol
        )
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.02, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {vol_final:.6f}"
    
        # Cylindrical faces: outer surface, inner surface, small hole = at least 3
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 3, \
            f"Cylindrical faces: expected >= 3, got {cyl_face_count}"
    
        # Bottom face exists at z=0
        bottom_faces = result.faces("<Z").size()
        assert bottom_faces >= 1, \
            f"Bottom face: expected >= 1, got {bottom_faces}"
    
        # Top face exists at z=total_height
        top_faces = result.faces(">Z").size()
        assert top_faces >= 1, \
            f"Top face: expected >= 1, got {top_faces}"
    
        # Small hole: check that a point inside the hole is NOT inside the solid
        # The hole center is at (0, 0, small_hole_depth/2) from bottom
        hole_center_point = (0, 0, small_hole_depth / 2.0)
        is_inside = result.val().isInside(hole_center_point)
        assert not is_inside, \
            f"Point inside small hole should be outside solid, but isInside={is_inside}"
    
        # Check that a point in the wall IS inside the solid
        wall_mid_r = (outer_radius + inner_radius) / 2.0
        wall_point = (wall_mid_r, 0, height / 2.0 + bottom_thickness)
        is_wall_inside = result.val().isInside(wall_point)
        assert is_wall_inside, \
            f"Point in wall should be inside solid, but isInside={is_wall_inside}"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00522355/gpt_generated.stl')
