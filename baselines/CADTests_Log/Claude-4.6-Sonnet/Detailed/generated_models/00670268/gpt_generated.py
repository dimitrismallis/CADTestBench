import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        # Large cylinder
        large_h = 0.75
        large_d = 0.470339
        large_r = large_d / 2.0  # 0.235169
    
        # Second cylinder
        small_h = 0.082627
        small_d = 0.152542
        small_r = small_d / 2.0  # 0.076271
    
        # Third cylinder
        third_h = 0.190678
        third_d = 0.075981
        third_r = third_d / 2.0  # 0.037990
    
        # Padding from edge of large cylinder
        padding = 0.247881
    
        # Offset for second/third cylinders: "slightly below center"
        # offset = large_r - padding (negative = below center in Y)
        offset_y = large_r - padding  # 0.235169 - 0.247881 = -0.012712
    
        print(f"[Params] large_r={large_r:.6f}, small_r={small_r:.6f}, third_r={third_r:.6f}")
        print(f"[Params] offset_y={offset_y:.6f}")
    
        # --- Step 1: Large cylinder centered at origin, axis along Z ---
        # height=0.75, so it spans z=-0.375 to z=+0.375
        large_cyl = cq.Workplane("XY").cylinder(large_h, large_r)
    
        # --- Debug: Step 1 ---
        bb1 = large_cyl.val().BoundingBox()
        vol1 = large_cyl.val().Volume()
        expected_vol1 = math.pi * large_r**2 * large_h
        print(f"[Step 1 - Large Cyl] BBox: x={bb1.xlen:.4f}, y={bb1.ylen:.4f}, z={bb1.zlen:.4f}")
        print(f"[Step 1 - Large Cyl] Expected: x={large_d:.4f}, y={large_d:.4f}, z={large_h:.4f}")
        print(f"[Step 1 - Large Cyl] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Large Cyl] Faces: {large_cyl.faces().size()} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Large Cyl] {'PASS' if abs(bb1.zlen - large_h) < 0.01 else 'MISMATCH: z height wrong'}")
    
        # --- Step 2: Second cylinder protruding from bottom face (z=-0.375) ---
        # Center of second cylinder: (0, offset_y, -0.375 - small_h/2)
        # It protrudes downward from the bottom face
        bottom_z = -large_h / 2.0  # -0.375
        small_cyl_center_z = bottom_z - small_h / 2.0
    
        print(f"[Params] bottom_z={bottom_z:.6f}, small_cyl_center_z={small_cyl_center_z:.6f}")
    
        # Create second cylinder and union with large
        small_cyl = (
            cq.Workplane("XY")
            .workplane(offset=small_cyl_center_z)
            .center(0, offset_y)
            .cylinder(small_h, small_r)
        )
    
        # --- Debug: Step 2 ---
        bb2 = small_cyl.val().BoundingBox()
        vol2 = small_cyl.val().Volume()
        expected_vol2 = math.pi * small_r**2 * small_h
        print(f"[Step 2 - Small Cyl] BBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Small Cyl] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Small Cyl] zmin={bb2.zmin:.4f}, zmax={bb2.zmax:.4f}")
        print(f"[Step 2 - Small Cyl] Expected zmin={bottom_z - small_h:.4f}, zmax={bottom_z:.4f}")
        print(f"[Step 2 - Small Cyl] {'PASS' if abs(bb2.zlen - small_h) < 0.01 else 'MISMATCH: z height wrong'}")
    
        # --- Step 3: Third cylinder concentric with second, protrudes further outward ---
        # "protrudes outward" = further in -Z direction from end of second cylinder
        third_cyl_bottom_z = bottom_z - small_h  # bottom of second cylinder
        third_cyl_center_z = third_cyl_bottom_z - third_h / 2.0
    
        print(f"[Params] third_cyl_center_z={third_cyl_center_z:.6f}")
    
        third_cyl = (
            cq.Workplane("XY")
            .workplane(offset=third_cyl_center_z)
            .center(0, offset_y)
            .cylinder(third_h, third_r)
        )
    
        # --- Debug: Step 3 ---
        bb3 = third_cyl.val().BoundingBox()
        vol3 = third_cyl.val().Volume()
        expected_vol3 = math.pi * third_r**2 * third_h
        print(f"[Step 3 - Third Cyl] BBox: x={bb3.xlen:.4f}, y={bb3.ylen:.4f}, z={bb3.zlen:.4f}")
        print(f"[Step 3 - Third Cyl] Volume: {vol3:.6f}, Expected: {expected_vol3:.6f}")
        print(f"[Step 3 - Third Cyl] zmin={bb3.zmin:.4f}, zmax={bb3.zmax:.4f}")
        print(f"[Step 3 - Third Cyl] Expected zmin={third_cyl_bottom_z - third_h:.4f}, zmax={third_cyl_bottom_z:.4f}")
        print(f"[Step 3 - Third Cyl] {'PASS' if abs(bb3.zlen - third_h) < 0.01 else 'MISMATCH: z height wrong'}")
    
        # --- Step 4: Union all three cylinders ---
        # Use CadQuery union operations
        assembly = large_cyl.union(small_cyl).union(third_cyl)
    
        # --- Debug: Step 4 ---
        bb4 = assembly.val().BoundingBox()
        vol4 = assembly.val().Volume()
        total_expected_vol = expected_vol1 + expected_vol2 + expected_vol3
        print(f"[Step 4 - Union] BBox: x={bb4.xlen:.4f}, y={bb4.ylen:.4f}, z={bb4.zlen:.4f}")
        print(f"[Step 4 - Union] Volume: {vol4:.6f}, Expected ~{total_expected_vol:.6f}")
        print(f"[Step 4 - Union] Faces: {assembly.faces().size()}")
        # Expected z span: from third_cyl bottom to large_cyl top
        expected_zmin = third_cyl_bottom_z - third_h
        expected_zmax = large_h / 2.0
        print(f"[Step 4 - Union] zmin={bb4.zmin:.4f} (expected {expected_zmin:.4f}), zmax={bb4.zmax:.4f} (expected {expected_zmax:.4f})")
        print(f"[Step 4 - Union] {'PASS' if abs(bb4.zmax - expected_zmax) < 0.01 else 'MISMATCH: zmax wrong'}")
    
        # --- Step 5: Rotate entire assembly -90 degrees around Y-axis ---
        # rotate(axisStartPoint, axisEndPoint, angleDegrees)
        result = assembly.rotate((0, 0, 0), (0, 1, 0), -90)
    
        # --- Debug: Step 5 ---
        bb5 = result.val().BoundingBox()
        vol5 = result.val().Volume()
        print(f"[Step 5 - Rotated] BBox: x={bb5.xlen:.4f}, y={bb5.ylen:.4f}, z={bb5.zlen:.4f}")
        print(f"[Step 5 - Rotated] Volume: {vol5:.6f} (should be same as before rotation: {vol4:.6f})")
        print(f"[Step 5 - Rotated] xmin={bb5.xmin:.4f}, xmax={bb5.xmax:.4f}")
        print(f"[Step 5 - Rotated] ymin={bb5.ymin:.4f}, ymax={bb5.ymax:.4f}")
        print(f"[Step 5 - Rotated] zmin={bb5.zmin:.4f}, zmax={bb5.zmax:.4f}")
        # After -90° Y rotation: Z->X, X->-Z
        # Original z extent was [expected_zmin, expected_zmax]
        # After rotation: x extent should be [expected_zmin, expected_zmax] (approx)
        # Original x extent was [-large_r, large_r] -> after rotation: z extent
        print(f"[Step 5 - Rotated] Faces: {result.faces().size()}")
        print(f"[Step 5 - Rotated] {'PASS' if abs(vol5 - vol4) < 0.001 else 'MISMATCH: volume changed after rotation'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Volume should be preserved after rotation
        assert abs(vol5 - vol4) < 0.001, f"Volume changed after rotation: {vol5:.6f} vs {vol4:.6f}"
    
        # Volume should be approximately sum of three cylinders (they don't overlap significantly)
        assert abs(vol5 - total_expected_vol) / total_expected_vol < 0.05, \
            f"Total volume: expected ~{total_expected_vol:.6f}, got {vol5:.6f}"
    
        # After -90° Y rotation, the original Z axis maps to X axis
        # Original total Z span = large_h + small_h + third_h = 0.75 + 0.082627 + 0.190678 = 1.023305
        # But the cylinders are stacked, so total z span before rotation:
        total_z_span = large_h / 2.0 - (third_cyl_bottom_z - third_h)
        print(f"[Final] total_z_span before rotation = {total_z_span:.6f}")
        # After -90° Y rotation, Z->X, so xlen should equal total_z_span
        assert abs(bb5.xlen - total_z_span) < TOL, \
            f"X length after rotation: expected {total_z_span:.4f}, got {bb5.xlen:.4f}"
    
        # Y extent should be the diameter of the large cylinder (largest)
        assert abs(bb5.ylen - large_d) < TOL, \
            f"Y length after rotation: expected {large_d:.4f}, got {bb5.ylen:.4f}"
    
        # Z extent after rotation: original X extent = large_d (largest cylinder dominates)
        assert abs(bb5.zlen - large_d) < TOL, \
            f"Z length after rotation: expected {large_d:.4f}, got {bb5.zlen:.4f}"
    
        # Check cylindrical faces exist (at least 3 for 3 cylinders)
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Final] Cylindrical faces: {cyl_faces}")
        assert cyl_faces >= 3, f"Expected at least 3 cylindrical faces, got {cyl_faces}"
    
        # Check the assembly has reasonable face count (union of 3 cylinders)
        total_faces = result.faces().size()
        print(f"[Final] Total faces: {total_faces}")
        assert total_faces >= 7, f"Expected at least 7 faces, got {total_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670268/gpt_generated.stl')
