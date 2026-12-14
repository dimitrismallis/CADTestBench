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
        block_l = 0.5
        block_w = 0.5
        block_h = 0.633333
    
        cyl_h = 0.116667
        cyl_d = 0.316667
        cyl_r = cyl_d / 2.0  # 0.158333
    
        cav_l = 0.411666
        cav_w = 0.411666
        cav_d = 0.533333
        cav_recess = 0.05  # cavity bottom is 0.05 above the block bottom
    
        # --- Step 1: Base rectangular block centered at origin ---
        result = cq.Workplane("XY").box(block_l, block_w, block_h)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Block] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Block] Expected: {block_l} x {block_w} x {block_h}")
        vol = result.val().Volume()
        expected_vol = block_l * block_w * block_h
        print(f"[Step 1 - Block] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Block] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Block] {'PASS' if abs(bb.xlen - block_l) < 0.001 and abs(bb.ylen - block_w) < 0.001 and abs(bb.zlen - block_h) < 0.001 else 'MISMATCH: block dimensions wrong'}")
    
        # --- Step 2: Add cylinder on top of block ---
        # Top face of block is at z = block_h/2 = 0.316667
        # Cylinder is centered on top face, extends upward
        top_z = block_h / 2.0
        result = (
            result
            .faces(">Z").workplane()
            .circle(cyl_r)
            .extrude(cyl_h)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Cylinder] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        expected_total_h = block_h + cyl_h
        print(f"[Step 2 - Cylinder] Expected total height: {expected_total_h:.6f}")
        print(f"[Step 2 - Cylinder] Expected XY span: {block_l} x {block_w} (block dominates)")
        vol = result.val().Volume()
        cyl_vol = math.pi * cyl_r**2 * cyl_h
        expected_vol = block_l * block_w * block_h + cyl_vol
        print(f"[Step 2 - Cylinder] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Cylinder] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 2 - Cylinder] {'PASS' if abs(bb.zlen - expected_total_h) < 0.001 else 'MISMATCH: total height wrong'}")
    
        # --- Step 3: Hollow out cavity from bottom ---
        # Cavity: 0.411666 x 0.411666 x 0.533333
        # Recessed 0.05 from bottom → cavity bottom is 0.05 above block bottom
        # Block bottom is at z = -block_h/2 = -0.316667
        # Cavity bottom (in world coords, before translation) = -0.316667 + 0.05 = -0.266667
        # Cavity top = -0.266667 + 0.533333 = +0.266666
        # We cut from the bottom face upward
        # The cavity is a box cut: we select bottom face, go up 0.05 (recess), then cut upward 0.533333
        # Strategy: use bottom face workplane, offset up by cav_recess, then cut a box upward
    
        # Use bottom face workplane offset by cav_recess (into the solid)
        result = (
            result
            .faces("<Z").workplane(offset=-cav_recess)
            .rect(cav_l, cav_w)
            .cutBlind(-cav_d)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        print(f"[Step 3 - Cavity] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - Cavity] Expected: {block_l} x {block_w} x {expected_total_h:.6f}")
        vol = result.val().Volume()
        cav_vol = cav_l * cav_w * cav_d
        expected_vol_with_cav = block_l * block_w * block_h + cyl_vol - cav_vol
        print(f"[Step 3 - Cavity] Volume: {vol:.6f} (expected ~{expected_vol_with_cav:.6f})")
        print(f"[Step 3 - Cavity] Faces: {result.faces().size()}")
        print(f"[Step 3 - Cavity] {'PASS' if abs(bb.xlen - block_l) < 0.001 and abs(bb.ylen - block_w) < 0.001 else 'MISMATCH: XY dimensions wrong'}")
    
        # --- Step 4: Translate so block bottom aligns with z=0 ---
        # Current block bottom is at z = -block_h/2
        # Shift up by block_h/2
        shift_z = block_h / 2.0
        result = result.translate((0, 0, shift_z))
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        print(f"[Step 4 - Translate] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 4 - Translate] zmin={bb.zmin:.6f} (expected: 0.0)")
        print(f"[Step 4 - Translate] zmax={bb.zmax:.6f} (expected: {block_h + cyl_h:.6f})")
        print(f"[Step 4 - Translate] {'PASS' if abs(bb.zmin) < 0.001 else 'MISMATCH: base not at z=0'}")
    
        # Verify cavity position after translation
        # Cavity bottom should be at z = cav_recess = 0.05
        # Cavity top should be at z = cav_recess + cav_d = 0.05 + 0.533333 = 0.583333
        # Check by probing inside the cavity
        cavity_probe_z = cav_recess + cav_d / 2.0  # midpoint of cavity
        probe_point = (0, 0, cavity_probe_z)
        solid = result.val()
        is_inside = solid.isInside(probe_point)
        print(f"[Step 4 - Cavity check] Probe at cavity midpoint {probe_point}: isInside={is_inside} (expected: False = hollow)")
    
        # Probe just below cavity bottom (should be solid wall)
        wall_probe = (0, 0, cav_recess / 2.0)
        is_wall = solid.isInside(wall_probe)
        print(f"[Step 4 - Wall check] Probe at wall {wall_probe}: isInside={is_wall} (expected: True = solid)")
    
        # --- Final object verification ---
        TOL = 0.001
    
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - block_l) < TOL, f"X length: expected {block_l}, got {bb.xlen}"
        assert abs(bb.ylen - block_w) < TOL, f"Y length: expected {block_w}, got {bb.ylen}"
        assert abs(bb.zlen - (block_h + cyl_h)) < TOL, f"Z length: expected {block_h + cyl_h:.6f}, got {bb.zlen:.6f}"
    
        # Base at z=0
        assert abs(bb.zmin) < TOL, f"Base Z: expected 0.0, got {bb.zmin}"
    
        # Top at block_h + cyl_h
        expected_zmax = block_h + cyl_h
        assert abs(bb.zmax - expected_zmax) < TOL, f"Top Z: expected {expected_zmax:.6f}, got {bb.zmax:.6f}"
    
        # Volume check
        vol = result.val().Volume()
        cyl_vol = math.pi * cyl_r**2 * cyl_h
        cav_vol = cav_l * cav_w * cav_d
        expected_vol = block_l * block_w * block_h + cyl_vol - cav_vol
        # Allow 1% tolerance for floating point
        assert abs(vol - expected_vol) / expected_vol < 0.01, f"Volume: expected {expected_vol:.6f}, got {vol:.6f}"
    
        # Cylindrical face (cylinder side)
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 1, f"Cylindrical faces: expected >= 1, got {cyl_face_count}"
    
        # Cavity is hollow (probe inside cavity should be outside solid)
        cavity_mid_z = cav_recess + cav_d / 2.0
        assert not result.val().isInside((0, 0, cavity_mid_z)), \
            f"Cavity midpoint should be outside solid (hollow), but isInside=True"
    
        # Wall below cavity is solid
        assert result.val().isInside((0, 0, cav_recess / 2.0)), \
            f"Wall below cavity should be inside solid, but isInside=False"
    
        # Cylinder top is at expected height
        assert abs(bb.zmax - (block_h + cyl_h)) < TOL, \
            f"Cylinder top: expected {block_h + cyl_h:.6f}, got {bb.zmax:.6f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520726/gpt_generated.stl')
