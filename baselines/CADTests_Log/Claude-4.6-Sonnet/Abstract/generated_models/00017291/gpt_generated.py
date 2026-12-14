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
        cube_size = 40.0          # large cube side length
        prism_size = cube_size / 4  # = 10.0, 1/4th the size
    
        # --- Step 1: Large cube centered at origin ---
        # Spans X: [-20, 20], Y: [-20, 20], Z: [-20, 20]
        cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size)
    
        # Store the cube Shape object immediately for later inspection
        cube_shape = cube.val()
    
        # --- Debug: Step 1 ---
        bb = cube_shape.BoundingBox()
        vol = cube_shape.Volume()
        expected_vol = cube_size ** 3
        print(f"[Step 1 - Cube] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Cube] Expected: {cube_size} x {cube_size} x {cube_size}")
        print(f"[Step 1 - Cube] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Cube] xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}")
        print(f"[Step 1 - Cube] ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f}")
        print(f"[Step 1 - Cube] zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
        # Count faces on the Shape object directly
        cube_face_count = len(cube_shape.Faces())
        print(f"[Step 1 - Cube] Faces (on Shape): {cube_face_count} (expected: 6)")
        print(f"[Step 1 - Cube] {'PASS' if abs(bb.xlen - cube_size) < 0.01 and abs(bb.ylen - cube_size) < 0.01 and abs(bb.zlen - cube_size) < 0.01 and cube_face_count == 6 else 'MISMATCH: cube wrong'}")
    
        # --- Step 2: Right triangular prism (raw, before translation) ---
        # Right triangle cross-section with legs = prism_size = 10mm
        # Built on XZ workplane, extruded along -Y direction.
        # Raw prism spans: X:[0,10], Y:[-10,0], Z:[0,10]
        prism_raw = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(prism_size, 0)
            .lineTo(0, prism_size)
            .close()
            .extrude(prism_size)
        )
    
        prism_raw_shape = prism_raw.val()
    
        # --- Debug: Step 2 ---
        bb2 = prism_raw_shape.BoundingBox()
        vol2 = prism_raw_shape.Volume()
        expected_vol2 = 0.5 * prism_size * prism_size * prism_size  # 500
        prism_raw_face_count = len(prism_raw_shape.Faces())
        print(f"\n[Step 2 - Prism raw] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Prism raw] xmin={bb2.xmin:.2f}, xmax={bb2.xmax:.2f}")
        print(f"[Step 2 - Prism raw] ymin={bb2.ymin:.2f}, ymax={bb2.ymax:.2f}")
        print(f"[Step 2 - Prism raw] zmin={bb2.zmin:.2f}, zmax={bb2.zmax:.2f}")
        print(f"[Step 2 - Prism raw] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Prism raw] Faces (on Shape): {prism_raw_face_count} (expected: 5)")
        print(f"[Step 2 - Prism raw] {'PASS' if abs(vol2 - expected_vol2) < 0.1 and prism_raw_face_count == 5 else 'MISMATCH: prism wrong'}")
    
        # --- Step 3: Translate prism to touch cube's right face with two aligned edges ---
        # Raw prism spans: X:[0,10], Y:[-10,0], Z:[0,10]
        # Target position:
        #   X: [20, 30]   → translate X by +20  (prism xmin=20 touches cube xmax=20)
        #   Y: [-20, -10] → translate Y by -10  (prism ymin=-20 aligns with cube ymin=-20)
        #   Z: [-20, -10] → translate Z by -20  (prism zmin=-20 aligns with cube zmin=-20)
        #
        # Two aligned edges:
        #   Edge 1: at X=20, Z=-20, Y from -20 to -10
        #           (prism bottom edge of vertical-leg face = cube bottom-right edge portion)
        #   Edge 2: at X=20, Y=-20, Z from -20 to -10
        #           (prism front edge of vertical-leg face = cube front-right edge portion)
        tx, ty, tz = 20.0, -10.0, -20.0
        prism_translated = prism_raw.translate((tx, ty, tz))
        prism_shape = prism_translated.val()
    
        # --- Debug: Step 3 ---
        bb3 = prism_shape.BoundingBox()
        vol3 = prism_shape.Volume()
        prism_face_count = len(prism_shape.Faces())
        print(f"\n[Step 3 - Prism translated] BoundingBox:")
        print(f"  X: [{bb3.xmin:.2f}, {bb3.xmax:.2f}] len={bb3.xlen:.2f}")
        print(f"  Y: [{bb3.ymin:.2f}, {bb3.ymax:.2f}] len={bb3.ylen:.2f}")
        print(f"  Z: [{bb3.zmin:.2f}, {bb3.zmax:.2f}] len={bb3.zlen:.2f}")
        print(f"[Step 3 - Prism translated] Volume: {vol3:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 3 - Prism translated] Faces (on Shape): {prism_face_count} (expected: 5)")
        aligned_x = abs(bb3.xmin - 20.0) < 0.01
        aligned_z = abs(bb3.zmin - (-20.0)) < 0.01
        aligned_y = abs(bb3.ymin - (-20.0)) < 0.01
        touches_x = abs(bb3.xmin - bb.xmax) < 0.01
        print(f"[Step 3 - Prism translated] Prism xmin=20 (touches cube xmax=20): {aligned_x}")
        print(f"[Step 3 - Prism translated] Prism zmin=-20 (aligns with cube zmin=-20): {aligned_z}")
        print(f"[Step 3 - Prism translated] Prism ymin=-20 (aligns with cube ymin=-20): {aligned_y}")
        print(f"[Step 3 - Prism translated] {'PASS' if aligned_x and aligned_z and aligned_y and touches_x else 'MISMATCH: alignment wrong'}")
    
        # --- Step 4: Combine into a compound (two separate touching shapes) ---
        result = cube.add(prism_translated)
    
        # --- Debug: Step 4 ---
        n_solids = result.solids().size()
        total_vol = sum(s.Volume() for s in result.solids().vals())
        expected_total = expected_vol + expected_vol2
        print(f"\n[Step 4 - Combined] Number of solids: {n_solids} (expected: 2)")
        print(f"[Step 4 - Combined] Total volume: {total_vol:.2f} (expected: {expected_total:.2f})")
        print(f"[Step 4 - Combined] {'PASS' if n_solids == 2 and abs(total_vol - expected_total) < 1.0 else 'MISMATCH'}")
    
        # --- Step 5: Verify edge alignment geometry ---
        # Point inside cube near the right face
        pt_in_cube  = cube_shape.isInside(cq.Vector(19.9, -15.0, -15.0))
        # Point inside prism near the touching face
        pt_in_prism = prism_shape.isInside(cq.Vector(20.5, -15.0, -15.0))
        # Corner point shared by both shapes (on boundary)
        pt_cube_corner  = cube_shape.isInside(cq.Vector(19.99, -19.99, -19.99))
        pt_prism_corner = prism_shape.isInside(cq.Vector(20.01, -19.99, -19.99))
    
        print(f"\n[Step 5 - Edge alignment] Point inside cube near X=20 face: {pt_in_cube}")
        print(f"[Step 5 - Edge alignment] Point inside prism near X=20 face: {pt_in_prism}")
        print(f"[Step 5 - Edge alignment] Cube has geometry near corner (20,-20,-20): {pt_cube_corner}")
        print(f"[Step 5 - Edge alignment] Prism has geometry near corner (20,-20,-20): {pt_prism_corner}")
        print(f"[Step 5 - Edge alignment] {'PASS' if pt_in_cube and pt_in_prism else 'MISMATCH: geometry check failed'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Use Shape objects (not Workplane) for face counts to avoid compound contamination
        cube_bb  = cube_shape.BoundingBox()
        prism_bb = prism_shape.BoundingBox()
    
        # Cube dimensions
        assert abs(cube_bb.xlen - cube_size) < TOL, f"Cube X: expected {cube_size}, got {cube_bb.xlen}"
        assert abs(cube_bb.ylen - cube_size) < TOL, f"Cube Y: expected {cube_size}, got {cube_bb.ylen}"
        assert abs(cube_bb.zlen - cube_size) < TOL, f"Cube Z: expected {cube_size}, got {cube_bb.zlen}"
        assert abs(cube_shape.Volume() - cube_size**3) < 1.0, \
            f"Cube volume: expected {cube_size**3}, got {cube_shape.Volume()}"
    
        # Prism dimensions (1/4th the size of cube)
        assert abs(prism_bb.xlen - prism_size) < TOL, f"Prism X: expected {prism_size}, got {prism_bb.xlen}"
        assert abs(prism_bb.ylen - prism_size) < TOL, f"Prism Y: expected {prism_size}, got {prism_bb.ylen}"
        assert abs(prism_bb.zlen - prism_size) < TOL, f"Prism Z: expected {prism_size}, got {prism_bb.zlen}"
        assert abs(prism_size - cube_size / 4) < TOL, \
            f"Prism size should be 1/4 of cube: {prism_size} vs {cube_size/4}"
        assert abs(prism_shape.Volume() - expected_vol2) < 1.0, \
            f"Prism volume: expected {expected_vol2}, got {prism_shape.Volume()}"
    
        # Two separate solids in the result
        assert result.solids().size() == 2, f"Expected 2 solids, got {result.solids().size()}"
    
        # Touching: prism xmin == cube xmax == 20
        assert abs(prism_bb.xmin - cube_bb.xmax) < TOL, \
            f"Prism should touch cube at X=20: prism xmin={prism_bb.xmin}, cube xmax={cube_bb.xmax}"
    
        # Edge alignment 1: prism bottom (zmin) aligns with cube bottom (zmin) at Z=-20
        assert abs(prism_bb.zmin - cube_bb.zmin) < TOL, \
            f"Bottom edge alignment: prism zmin={prism_bb.zmin}, cube zmin={cube_bb.zmin}"
    
        # Edge alignment 2: prism front (ymin) aligns with cube front (ymin) at Y=-20
        assert abs(prism_bb.ymin - cube_bb.ymin) < TOL, \
            f"Front edge alignment: prism ymin={prism_bb.ymin}, cube ymin={cube_bb.ymin}"
    
        # Face counts on Shape objects (not Workplane, to avoid compound contamination)
        assert len(cube_shape.Faces()) == 6, \
            f"Cube should have 6 faces, got {len(cube_shape.Faces())}"
        assert len(prism_shape.Faces()) == 5, \
            f"Prism should have 5 faces, got {len(prism_shape.Faces())}"
    
        # Total volume
        total_vol_check = cube_shape.Volume() + prism_shape.Volume()
        expected_total_vol = cube_size**3 + 0.5 * prism_size**3
        assert abs(total_vol_check - expected_total_vol) < 1.0, \
            f"Total volume: expected {expected_total_vol}, got {total_vol_check}"
    
        print("\n[Final verification] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00017291/gpt_generated.stl')
