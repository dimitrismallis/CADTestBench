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
        cyl_height = 0.325804   # cylinder width/height
        cyl_diameter = 0.651607
        cyl_radius = cyl_diameter / 2.0  # 0.325804 (approx)
    
        block_width = 0.201998   # X direction
        block_height = 0.065161  # Z direction
        block_length = 0.839006  # Y direction
    
        # --- Step 1: Create the base cylinder ---
        # Cylinder axis along Z, centered at origin
        # height = cyl_height, radius = cyl_radius
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Cylinder] Expected: x={cyl_diameter:.6f}, y={cyl_diameter:.6f}, z={cyl_height:.6f}")
        vol_cyl = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 1 - Cylinder] Volume: {result.val().Volume():.6f} (expected: {vol_cyl:.6f})")
        print(f"[Step 1 - Cylinder] Faces: {result.faces().size()} (expected: 3 for cylinder)")
        x_ok = abs(bb.xlen - cyl_diameter) < 0.001
        y_ok = abs(bb.ylen - cyl_diameter) < 0.001
        z_ok = abs(bb.zlen - cyl_height) < 0.001
        print(f"[Step 1 - Cylinder] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create and position the rectangular block ---
        # The block sits on top of the cylinder's flat top face
        # Top face of cylinder is at z = cyl_height/2
        # Block bottom at z = cyl_height/2, block top at z = cyl_height/2 + block_height
        # Block centered in X and Y
    
        # The block is centered=True by default, so its center is at origin of workplane
        # We need to place it so its bottom face aligns with top of cylinder
        # Block center Z = cyl_height/2 + block_height/2
    
        block_z_center = cyl_height / 2.0 + block_height / 2.0
    
        # Create the block as a separate workplane and union it
        block = (
            cq.Workplane("XY")
            .box(block_width, block_length, block_height, centered=True)
            .translate((0, 0, block_z_center))
        )
    
        # --- Debug: Step 2 (block alone) ---
        bb_block = block.val().BoundingBox()
        print(f"[Step 2 - Block] BoundingBox: x={bb_block.xlen:.6f}, y={bb_block.ylen:.6f}, z={bb_block.zlen:.6f}")
        print(f"[Step 2 - Block] Expected: x={block_width:.6f}, y={block_length:.6f}, z={block_height:.6f}")
        print(f"[Step 2 - Block] Z range: [{bb_block.zmin:.6f}, {bb_block.zmax:.6f}]")
        print(f"[Step 2 - Block] Expected Z range: [{cyl_height/2:.6f}, {cyl_height/2 + block_height:.6f}]")
        x_ok = abs(bb_block.xlen - block_width) < 0.001
        y_ok = abs(bb_block.ylen - block_length) < 0.001
        z_ok = abs(bb_block.zlen - block_height) < 0.001
        zmin_ok = abs(bb_block.zmin - cyl_height/2) < 0.001
        print(f"[Step 2 - Block] {'PASS' if x_ok and y_ok and z_ok and zmin_ok else 'MISMATCH: block dimensions/position wrong'}")
    
        # --- Step 3: Union the cylinder and block ---
        result = result.union(block)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        print(f"[Step 3 - Union] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        expected_x = cyl_diameter  # cylinder is wider in X
        expected_y = block_length  # block is longer in Y
        expected_z = cyl_height / 2.0 + block_height  # from bottom of cyl to top of block
        # Actually cylinder goes from -cyl_height/2 to +cyl_height/2, block from cyl_height/2 to cyl_height/2+block_height
        expected_z_total = cyl_height + block_height
        print(f"[Step 3 - Union] Expected: x={expected_x:.6f}, y={expected_y:.6f}, z={expected_z_total:.6f}")
        print(f"[Step 3 - Union] Z range: [{bb.zmin:.6f}, {bb.zmax:.6f}]")
        vol_block = block_width * block_length * block_height
        # The block sits on top, no overlap with cylinder (block starts at z=cyl_height/2 which is the top face)
        # Actually there might be a tiny overlap at the interface, but volume should be approximately sum
        expected_vol = vol_cyl + vol_block
        print(f"[Step 3 - Union] Volume: {result.val().Volume():.6f} (expected ~{expected_vol:.6f})")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        x_ok = abs(bb.xlen - expected_x) < 0.001
        y_ok = abs(bb.ylen - expected_y) < 0.001
        z_ok = abs(bb.zlen - expected_z_total) < 0.001
        print(f"[Step 3 - Union] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH: union dimensions wrong'}")
    
        # --- Final object verification ---
        TOL = 0.005
        bb = result.val().BoundingBox()
    
        # X extent: cylinder diameter dominates
        assert abs(bb.xlen - cyl_diameter) < TOL, \
            f"X extent: expected {cyl_diameter:.6f}, got {bb.xlen:.6f}"
    
        # Y extent: block length dominates (longer than cylinder diameter)
        assert abs(bb.ylen - block_length) < TOL, \
            f"Y extent: expected {block_length:.6f}, got {bb.ylen:.6f}"
    
        # Z extent: cylinder height + block height
        expected_z_total = cyl_height + block_height
        assert abs(bb.zlen - expected_z_total) < TOL, \
            f"Z extent: expected {expected_z_total:.6f}, got {bb.zlen:.6f}"
    
        # Z min should be at -cyl_height/2
        assert abs(bb.zmin - (-cyl_height / 2.0)) < TOL, \
            f"Z min: expected {-cyl_height/2:.6f}, got {bb.zmin:.6f}"
    
        # Z max should be at cyl_height/2 + block_height
        expected_zmax = cyl_height / 2.0 + block_height
        assert abs(bb.zmax - expected_zmax) < TOL, \
            f"Z max: expected {expected_zmax:.6f}, got {bb.zmax:.6f}"
    
        # Volume check: cylinder + block (no significant overlap)
        vol_cyl = math.pi * cyl_radius**2 * cyl_height
        vol_block = block_width * block_length * block_height
        expected_vol = vol_cyl + vol_block
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.05, \
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Should have cylindrical faces (from the cylinder)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, \
            f"Cylindrical faces: expected >= 1, got {cyl_faces}"
    
        # Should have planar faces (top/bottom of cylinder + block faces)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 4, \
            f"Planar faces: expected >= 4, got {planar_faces}"
    
        print(f"\n[Final Verification] All assertions passed!")
        print(f"[Final Verification] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Final Verification] Volume: {actual_vol:.6f}")
        print(f"[Final Verification] Cylindrical faces: {cyl_faces}")
        print(f"[Final Verification] Planar faces: {planar_faces}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00689273/gpt_generated.stl')
