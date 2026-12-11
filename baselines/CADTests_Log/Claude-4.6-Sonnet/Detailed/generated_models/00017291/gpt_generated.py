import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        cube_size = 0.747683
        tri_leg = 0.498375
        extrusion_len = cube_size  # 0.747683
    
        # The cube is centered at origin
        # It spans from -cube_size/2 to +cube_size/2 in X, Y, Z
        half = cube_size / 2.0  # ~0.373841
    
        # --- Step 1: Create the large cube ---
        cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size)
        cube_solid = cube.val()  # save solid reference immediately
    
        # --- Debug: Step 1 ---
        bb = cube_solid.BoundingBox()
        vol = cube_solid.Volume()
        expected_vol = cube_size ** 3
        # Count faces on a fresh workplane wrapping just this solid
        cube_face_count = cq.Workplane("XY").add(cube_solid).faces().size()
        print(f"[Step 1 - Cube] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Cube] Expected: {cube_size:.6f} x {cube_size:.6f} x {cube_size:.6f}")
        print(f"[Step 1 - Cube] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Cube] Faces: {cube_face_count} (expected: 6)")
        print(f"[Step 1 - Cube] {'PASS' if abs(bb.xlen - cube_size) < 0.001 and cube_face_count == 6 else 'MISMATCH: cube wrong'}")
    
        # --- Step 2: Create the right triangular prism ---
        # Right triangle with legs = tri_leg = 0.498375
        # Right angle vertex placed at (half, half) in XY
        # Legs extend in +X and +Y from (half, half)
        # Vertices:
        #   A = (half, half)           <- right angle vertex (aligns with cube corner)
        #   B = (half + tri_leg, half) <- along +X
        #   C = (half, half + tri_leg) <- along +Y
        # Extruded along Z from -half to +half (same Z range as cube)
    
        prism_origin = (half, half, -half)
    
        prism = (
            cq.Workplane(cq.Plane(origin=prism_origin, xDir=(1, 0, 0), normal=(0, 0, 1)))
            .moveTo(0, 0)
            .lineTo(tri_leg, 0)
            .lineTo(0, tri_leg)
            .close()
            .extrude(extrusion_len)
        )
        prism_solid = prism.val()  # save solid reference immediately
    
        # --- Debug: Step 2 ---
        bb2 = prism_solid.BoundingBox()
        tri_area = 0.5 * tri_leg * tri_leg
        prism_vol_expected = tri_area * extrusion_len
        cube_vol = cube_size ** 3
        prism_face_count = cq.Workplane("XY").add(prism_solid).faces().size()
        print(f"[Step 2 - Prism] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Prism] Expected xlen={tri_leg:.6f}, ylen={tri_leg:.6f}, zlen={extrusion_len:.6f}")
        print(f"[Step 2 - Prism] Volume: {prism_solid.Volume():.6f} (expected: {prism_vol_expected:.6f})")
        print(f"[Step 2 - Prism] Prism vol / Cube vol = {prism_solid.Volume() / cube_vol:.6f} (expected ~0.25)")
        print(f"[Step 2 - Prism] Faces: {prism_face_count} (expected: 5)")
        print(f"[Step 2 - Prism] xmin={bb2.xmin:.6f} (expected: {half:.6f})")
        print(f"[Step 2 - Prism] ymin={bb2.ymin:.6f} (expected: {half:.6f})")
        print(f"[Step 2 - Prism] zmin={bb2.zmin:.6f} (expected: {-half:.6f})")
        print(f"[Step 2 - Prism] {'PASS' if abs(bb2.xlen - tri_leg) < 0.001 and abs(bb2.ylen - tri_leg) < 0.001 and abs(bb2.zlen - extrusion_len) < 0.001 else 'MISMATCH: prism dimensions wrong'}")
    
        # --- Step 3: Combine into a compound (touching, not fused) ---
        result = cube.add(prism)
    
        # --- Debug: Step 3 ---
        solids = result.solids()
        print(f"[Step 3 - Combined] Number of solids: {solids.size()} (expected: 2)")
        print(f"[Step 3 - Combined] {'PASS' if solids.size() == 2 else 'MISMATCH: expected 2 solids'}")
    
        # Check bounding boxes using saved solid references
        cube_bb = cube_solid.BoundingBox()
        prism_bb = prism_solid.BoundingBox()
        overall_xmin = min(cube_bb.xmin, prism_bb.xmin)
        overall_xmax = max(cube_bb.xmax, prism_bb.xmax)
        overall_ymin = min(cube_bb.ymin, prism_bb.ymin)
        overall_ymax = max(cube_bb.ymax, prism_bb.ymax)
        overall_zmin = min(cube_bb.zmin, prism_bb.zmin)
        overall_zmax = max(cube_bb.zmax, prism_bb.zmax)
        expected_xlen_combined = cube_size + tri_leg
        expected_ylen_combined = cube_size + tri_leg
        expected_zlen_combined = cube_size
        print(f"[Step 3 - Combined] Overall X: {overall_xmin:.6f} to {overall_xmax:.6f} (len={overall_xmax-overall_xmin:.6f})")
        print(f"[Step 3 - Combined] Overall Y: {overall_ymin:.6f} to {overall_ymax:.6f} (len={overall_ymax-overall_ymin:.6f})")
        print(f"[Step 3 - Combined] Overall Z: {overall_zmin:.6f} to {overall_zmax:.6f} (len={overall_zmax-overall_zmin:.6f})")
        print(f"[Step 3 - Combined] Expected X len: {expected_xlen_combined:.6f}")
        print(f"[Step 3 - Combined] Expected Y len: {expected_ylen_combined:.6f}")
        print(f"[Step 3 - Combined] Expected Z len: {expected_zlen_combined:.6f}")
    
        # Verify touching
        print(f"[Step 3 - Touch check] Cube xmax={cube_bb.xmax:.6f}, Prism xmin={prism_bb.xmin:.6f}")
        print(f"[Step 3 - Touch check] Cube ymax={cube_bb.ymax:.6f}, Prism ymin={prism_bb.ymin:.6f}")
        print(f"[Step 3 - Touch check] {'PASS' if abs(cube_bb.xmax - prism_bb.xmin) < 0.001 else 'MISMATCH: shapes not touching in X'}")
        print(f"[Step 3 - Touch check] {'PASS' if abs(cube_bb.ymax - prism_bb.ymin) < 0.001 else 'MISMATCH: shapes not touching in Y'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Cube checks — use saved cube_solid reference
        cube_bb = cube_solid.BoundingBox()
        assert abs(cube_bb.xlen - cube_size) < TOL, \
            f"Cube X: expected {cube_size}, got {cube_bb.xlen}"
        assert abs(cube_bb.ylen - cube_size) < TOL, \
            f"Cube Y: expected {cube_size}, got {cube_bb.ylen}"
        assert abs(cube_bb.zlen - cube_size) < TOL, \
            f"Cube Z: expected {cube_size}, got {cube_bb.zlen}"
    
        # Face count via fresh workplane wrapping just the cube solid
        cube_face_count_final = cq.Workplane("XY").add(cube_solid).faces().size()
        assert cube_face_count_final == 6, \
            f"Cube faces: expected 6, got {cube_face_count_final}"
    
        cube_vol_actual = cube_solid.Volume()
        assert abs(cube_vol_actual - cube_size**3) < TOL, \
            f"Cube volume: expected {cube_size**3:.6f}, got {cube_vol_actual:.6f}"
    
        # Prism checks — use saved prism_solid reference
        prism_bb = prism_solid.BoundingBox()
        assert abs(prism_bb.xlen - tri_leg) < TOL, \
            f"Prism X: expected {tri_leg}, got {prism_bb.xlen}"
        assert abs(prism_bb.ylen - tri_leg) < TOL, \
            f"Prism Y: expected {tri_leg}, got {prism_bb.ylen}"
        assert abs(prism_bb.zlen - extrusion_len) < TOL, \
            f"Prism Z: expected {extrusion_len}, got {prism_bb.zlen}"
    
        # Face count via fresh workplane wrapping just the prism solid
        prism_face_count_final = cq.Workplane("XY").add(prism_solid).faces().size()
        assert prism_face_count_final == 5, \
            f"Prism faces: expected 5, got {prism_face_count_final}"
    
        # Prism volume check
        prism_vol_actual = prism_solid.Volume()
        expected_prism_vol = 0.5 * tri_leg * tri_leg * extrusion_len
        assert abs(prism_vol_actual - expected_prism_vol) < TOL, \
            f"Prism volume: expected {expected_prism_vol:.6f}, got {prism_vol_actual:.6f}"
    
        # Volume ratio check (prism is ~1/4 of cube by volume)
        ratio = prism_vol_actual / cube_vol_actual
        assert abs(ratio - 0.25) < 0.05, \
            f"Prism/Cube volume ratio: expected ~0.25, got {ratio:.6f}"
    
        # Touching check: cube's +X face at x=half, prism's -X face at x=half
        assert abs(cube_bb.xmax - prism_bb.xmin) < TOL, \
            f"Touch in X: cube xmax={cube_bb.xmax:.6f}, prism xmin={prism_bb.xmin:.6f}"
        assert abs(cube_bb.ymax - prism_bb.ymin) < TOL, \
            f"Touch in Y: cube ymax={cube_bb.ymax:.6f}, prism ymin={prism_bb.ymin:.6f}"
    
        # Z alignment: both span the same Z range
        assert abs(cube_bb.zmin - prism_bb.zmin) < TOL, \
            f"Z alignment bottom: cube zmin={cube_bb.zmin:.6f}, prism zmin={prism_bb.zmin:.6f}"
        assert abs(cube_bb.zmax - prism_bb.zmax) < TOL, \
            f"Z alignment top: cube zmax={cube_bb.zmax:.6f}, prism zmax={prism_bb.zmax:.6f}"
    
        # Two solids in result
        assert result.solids().size() == 2, \
            f"Expected 2 solids in compound, got {result.solids().size()}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00017291/gpt_generated.stl')
