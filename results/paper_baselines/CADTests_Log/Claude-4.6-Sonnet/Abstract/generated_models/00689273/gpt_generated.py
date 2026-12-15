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
        cyl_radius = 15.0       # wide cylinder radius
        cyl_height = 10.0       # short cylinder height
    
        block_length = 40.0     # longer than diameter (30mm), along X
        block_width  = 7.0      # narrow, radial direction (Y)
        block_height = 3.5      # very short, along Z
    
        # --- Step 1: Base cylinder (short, wide) ---
        # Cylinder axis along Z, centered at origin
        # Spans Z: -5 to +5, radius 15 in XY plane
        cylinder = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = cylinder.val().BoundingBox()
        vol = cylinder.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Cylinder] Expected: x={2*cyl_radius:.2f}, y={2*cyl_radius:.2f}, z={cyl_height:.2f}")
        print(f"[Step 1 - Cylinder] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Cylinder] Faces: {cylinder.faces().size()} (expected: 3 for cylinder)")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(bb.xlen - 2*cyl_radius) < 0.1 and abs(bb.zlen - cyl_height) < 0.1 else 'MISMATCH: cylinder dims wrong'}")
    
        # --- Step 2: Rectangular mouthpiece block ---
        # The block sits at the top of the cylinder's curved surface
        # "Top center" of curved surface = topmost point of the side = Y=+cyl_radius
        # The block extends outward in +Y direction from the cylinder top
        # Block inner face is tangent to cylinder at Y=+cyl_radius
        # Block center Y = cyl_radius + block_width/2
        # Block center Z = 0 (centered at cylinder mid-height)
        # Block: length=40 (X), width=7 (Y, radial), height=3.5 (Z)
    
        block_center_y = cyl_radius + block_width / 2.0
        block_center_z = 0.0  # centered at cylinder mid-height
    
        block = cq.Workplane("XY").box(
            block_length, block_width, block_height,
            centered=True
        ).translate((0, block_center_y, block_center_z))
    
        # --- Debug: Step 2 ---
        bb2 = block.val().BoundingBox()
        print(f"[Step 2 - Block] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Block] Expected: x={block_length:.2f}, y={block_width:.2f}, z={block_height:.2f}")
        print(f"[Step 2 - Block] Y range: {bb2.ymin:.2f} to {bb2.ymax:.2f}, Expected: {cyl_radius:.2f} to {cyl_radius+block_width:.2f}")
        print(f"[Step 2 - Block] Center Y: {(bb2.ymin+bb2.ymax)/2:.2f}, Expected: {block_center_y:.2f}")
        print(f"[Step 2 - Block] {'PASS' if abs(bb2.xlen - block_length) < 0.1 and abs(bb2.ylen - block_width) < 0.1 else 'MISMATCH: block dims wrong'}")
    
        # --- Step 3: Union cylinder and block ---
        result = cylinder.union(block)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        cyl_vol = math.pi * cyl_radius**2 * cyl_height
        block_vol = block_length * block_width * block_height
    
        # Correct Y extent calculation:
        # Cylinder spans Y: -cyl_radius to +cyl_radius  => -15 to +15
        # Block spans Y: +cyl_radius to +(cyl_radius+block_width) => +15 to +22
        # Total Y span: from -cyl_radius to +(cyl_radius+block_width) = 2*cyl_radius + block_width
        expected_xlen = block_length          # block (40) > cylinder diameter (30)
        expected_ylen = 2*cyl_radius + block_width  # 30 + 7 = 37
        expected_zlen = cyl_height            # cylinder height (10) > block height (3.5)
    
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Union] Expected X: {expected_xlen:.2f} (block is wider than cylinder)")
        print(f"[Step 3 - Union] Expected Y: {expected_ylen:.2f} (2*cyl_radius + block_width)")
        print(f"[Step 3 - Union] Expected Z: {expected_zlen:.2f}")
        print(f"[Step 3 - Union] Volume: {vol3:.2f}")
        print(f"[Step 3 - Union] Cylinder vol: {cyl_vol:.2f}, Block vol: {block_vol:.2f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
    
        x_ok = abs(bb3.xlen - expected_xlen) < 0.5
        y_ok = abs(bb3.ylen - expected_ylen) < 0.5
        z_ok = abs(bb3.zlen - expected_zlen) < 0.5
        print(f"[Step 3 - Union] X {'PASS' if x_ok else 'MISMATCH'}, Y {'PASS' if y_ok else 'MISMATCH'}, Z {'PASS' if z_ok else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.5
        bb_f = result.val().BoundingBox()
    
        # X extent: block is longer than cylinder diameter, so block dominates
        assert abs(bb_f.xlen - block_length) < TOL, \
            f"X extent: expected {block_length}, got {bb_f.xlen}"
    
        # Y extent: cylinder spans -cyl_radius to +cyl_radius, block adds block_width beyond +cyl_radius
        # Total = 2*cyl_radius + block_width = 30 + 7 = 37
        expected_ylen = 2 * cyl_radius + block_width
        assert abs(bb_f.ylen - expected_ylen) < TOL, \
            f"Y extent: expected {expected_ylen}, got {bb_f.ylen}"
    
        # Z extent: cylinder height dominates (block is very short, centered at Z=0)
        assert abs(bb_f.zlen - cyl_height) < TOL, \
            f"Z extent: expected {cyl_height}, got {bb_f.zlen}"
    
        # Y min should be at -cyl_radius (cylinder bottom in Y)
        assert abs(bb_f.ymin - (-cyl_radius)) < TOL, \
            f"Y min: expected {-cyl_radius}, got {bb_f.ymin}"
    
        # Y max should be at cyl_radius + block_width (block outer face)
        assert abs(bb_f.ymax - (cyl_radius + block_width)) < TOL, \
            f"Y max: expected {cyl_radius + block_width}, got {bb_f.ymax}"
    
        # Volume: union volume should be approximately cyl_vol + block_vol (tangent, minimal overlap)
        vol_f = result.val().Volume()
        cyl_vol = math.pi * cyl_radius**2 * cyl_height
        block_vol = block_length * block_width * block_height
        expected_vol_approx = cyl_vol + block_vol  # tangent contact = no overlap
        assert abs(vol_f - expected_vol_approx) < 5.0, \
            f"Volume: expected ~{expected_vol_approx:.2f}, got {vol_f:.2f}"
    
        # Block is longer than cylinder diameter
        assert block_length > 2 * cyl_radius, \
            f"Block should be longer than cylinder diameter: {block_length} vs {2*cyl_radius}"
    
        # Block is very short compared to cylinder height
        assert block_height < cyl_height / 2, \
            f"Block should be very short: {block_height} vs cylinder height {cyl_height}"
    
        # Block is narrow (width < cylinder diameter)
        assert block_width < 2 * cyl_radius, \
            f"Block should be narrow: {block_width} vs cylinder diameter {2*cyl_radius}"
    
        # The union should have cylindrical faces (from the cylinder)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Expected at least 1 cylindrical face, got {cyl_faces}"
    
        # The union should have planar faces (from both cylinder ends and block)
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 4, f"Expected at least 4 planar faces, got {plane_faces}"
    
        print(f"\n[Final Verification] ALL ASSERTIONS PASSED")
        print(f"[Final] BBox: {bb_f.xlen:.2f} x {bb_f.ylen:.2f} x {bb_f.zlen:.2f}")
        print(f"[Final] Volume: {vol_f:.2f}")
        print(f"[Final] Cylindrical faces: {cyl_faces}, Planar faces: {plane_faces}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00689273/gpt_generated.stl')
