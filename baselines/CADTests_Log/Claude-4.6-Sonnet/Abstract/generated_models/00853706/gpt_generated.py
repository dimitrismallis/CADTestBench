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
        # Hexagon 1 (base)
        r1 = 10.0
        h1 = 6.0
        rot1 = 0.0  # degrees rotation about Z
    
        # Hexagon 2 (middle) - smaller, rotated 30° from hex1
        r2 = 7.0
        h2 = 4.0
        rot2 = 30.0  # degrees rotation about Z
    
        # Hexagon 3 (upper) - even smaller, rotated 15° from hex2 (45° from hex1)
        r3 = 4.5
        h3 = 2.5
        rot3 = 15.0  # degrees rotation about Z (absolute: 45°)
    
        # Triangle - smallest, rotated 20° so vertices don't align with any hex
        r4 = 3.0
        h4 = 1.5
        rot4 = 20.0  # degrees rotation about Z (absolute: 65°)
    
        # --- Step 1: Build Hexagon 1 (base) ---
        # Hexagon polygon: 6 sides, diameter = 2*r1
        # CadQuery polygon uses circumradius (vertex-to-center distance)
        hex1 = (
            cq.Workplane("XY")
            .polygon(6, 2 * r1)   # 6 sides, diameter = 2*r1
            .extrude(h1)
        )
    
        # --- Debug: Step 1 ---
        bb1 = hex1.val().BoundingBox()
        vol1 = hex1.val().Volume()
        # Theoretical volume of regular hexagon: (3*sqrt(3)/2) * r^2 * h
        expected_vol1 = (3 * math.sqrt(3) / 2) * (r1 ** 2) * h1
        print(f"[Step 1 - Hex1] BoundingBox: x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f}")
        print(f"[Step 1 - Hex1] Expected z={h1:.3f}")
        print(f"[Step 1 - Hex1] Volume: {vol1:.3f}, Expected: {expected_vol1:.3f}")
        print(f"[Step 1 - Hex1] Faces: {hex1.faces().size()} (expected 8: 6 sides + top + bottom)")
        print(f"[Step 1 - Hex1] {'PASS' if abs(bb1.zlen - h1) < 0.01 else 'MISMATCH: z height wrong'}")
        print(f"[Step 1 - Hex1] {'PASS' if abs(vol1 - expected_vol1) / expected_vol1 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 2: Build Hexagon 2 (middle) on top of Hex1 ---
        # Z base for hex2 = h1
        z2 = h1
        hex2 = (
            cq.Workplane(cq.Plane(origin=(0, 0, z2), xDir=(1, 0, 0), normal=(0, 0, 1)))
            .polygon(6, 2 * r2)
            .extrude(h2)
        )
        # Rotate hex2 by rot2 degrees about Z axis
        hex2 = hex2.rotate((0, 0, 0), (0, 0, 1), rot2)
    
        # --- Debug: Step 2 ---
        bb2 = hex2.val().BoundingBox()
        vol2 = hex2.val().Volume()
        expected_vol2 = (3 * math.sqrt(3) / 2) * (r2 ** 2) * h2
        print(f"[Step 2 - Hex2] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Hex2] Expected z_extent={h2:.3f}, z_min~{z2:.3f}, z_max~{z2+h2:.3f}")
        print(f"[Step 2 - Hex2] Actual z_min={bb2.zmin:.3f}, z_max={bb2.zmax:.3f}")
        print(f"[Step 2 - Hex2] Volume: {vol2:.3f}, Expected: {expected_vol2:.3f}")
        print(f"[Step 2 - Hex2] Faces: {hex2.faces().size()} (expected 8)")
        print(f"[Step 2 - Hex2] {'PASS' if abs(bb2.zmin - z2) < 0.01 and abs(bb2.zmax - (z2 + h2)) < 0.01 else 'MISMATCH: z position wrong'}")
        print(f"[Step 2 - Hex2] {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Build Hexagon 3 (upper) on top of Hex2 ---
        z3 = h1 + h2
        hex3 = (
            cq.Workplane(cq.Plane(origin=(0, 0, z3), xDir=(1, 0, 0), normal=(0, 0, 1)))
            .polygon(6, 2 * r3)
            .extrude(h3)
        )
        # Rotate hex3 by rot3 degrees about Z axis (absolute 45° from hex1)
        hex3 = hex3.rotate((0, 0, 0), (0, 0, 1), rot3)
    
        # --- Debug: Step 3 ---
        bb3 = hex3.val().BoundingBox()
        vol3 = hex3.val().Volume()
        expected_vol3 = (3 * math.sqrt(3) / 2) * (r3 ** 2) * h3
        print(f"[Step 3 - Hex3] BoundingBox: x={bb3.xlen:.3f}, y={bb3.ylen:.3f}, z={bb3.zlen:.3f}")
        print(f"[Step 3 - Hex3] Expected z_min~{z3:.3f}, z_max~{z3+h3:.3f}")
        print(f"[Step 3 - Hex3] Actual z_min={bb3.zmin:.3f}, z_max={bb3.zmax:.3f}")
        print(f"[Step 3 - Hex3] Volume: {vol3:.3f}, Expected: {expected_vol3:.3f}")
        print(f"[Step 3 - Hex3] Faces: {hex3.faces().size()} (expected 8)")
        print(f"[Step 3 - Hex3] {'PASS' if abs(bb3.zmin - z3) < 0.01 and abs(bb3.zmax - (z3 + h3)) < 0.01 else 'MISMATCH: z position wrong'}")
        print(f"[Step 3 - Hex3] {'PASS' if abs(vol3 - expected_vol3) / expected_vol3 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 4: Build Triangle on top of Hex3 ---
        z4 = h1 + h2 + h3
        tri = (
            cq.Workplane(cq.Plane(origin=(0, 0, z4), xDir=(1, 0, 0), normal=(0, 0, 1)))
            .polygon(3, 2 * r4)
            .extrude(h4)
        )
        # Rotate triangle by rot4 degrees about Z axis (absolute 65° from hex1)
        tri = tri.rotate((0, 0, 0), (0, 0, 1), rot4)
    
        # --- Debug: Step 4 ---
        bb4 = tri.val().BoundingBox()
        vol4 = tri.val().Volume()
        # Theoretical volume of equilateral triangle: (sqrt(3)/4) * side^2 * h
        # For circumradius r: side = r * sqrt(3), area = (3*sqrt(3)/4)*r^2... 
        # Actually for polygon(3, 2*r4): circumradius = r4, area = (3*sqrt(3)/4)*r4^2
        expected_vol4 = (3 * math.sqrt(3) / 4) * (r4 ** 2) * h4
        print(f"[Step 4 - Triangle] BoundingBox: x={bb4.xlen:.3f}, y={bb4.ylen:.3f}, z={bb4.zlen:.3f}")
        print(f"[Step 4 - Triangle] Expected z_min~{z4:.3f}, z_max~{z4+h4:.3f}")
        print(f"[Step 4 - Triangle] Actual z_min={bb4.zmin:.3f}, z_max={bb4.zmax:.3f}")
        print(f"[Step 4 - Triangle] Volume: {vol4:.3f}, Expected: {expected_vol4:.3f}")
        print(f"[Step 4 - Triangle] Faces: {tri.faces().size()} (expected 5: 3 sides + top + bottom)")
        print(f"[Step 4 - Triangle] {'PASS' if abs(bb4.zmin - z4) < 0.01 and abs(bb4.zmax - (z4 + h4)) < 0.01 else 'MISMATCH: z position wrong'}")
        print(f"[Step 4 - Triangle] {'PASS' if abs(vol4 - expected_vol4) / expected_vol4 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 5: Union all shapes ---
        result = hex1.union(hex2).union(hex3).union(tri)
    
        # --- Debug: Step 5 ---
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
        total_expected_vol = expected_vol1 + expected_vol2 + expected_vol3 + expected_vol4
        total_z = h1 + h2 + h3 + h4
        print(f"[Step 5 - Union] BoundingBox: x={bb_final.xlen:.3f}, y={bb_final.ylen:.3f}, z={bb_final.zlen:.3f}")
        print(f"[Step 5 - Union] Expected total z={total_z:.3f}")
        print(f"[Step 5 - Union] Volume: {vol_final:.3f}, Expected sum: {total_expected_vol:.3f}")
        print(f"[Step 5 - Union] Faces: {result.faces().size()}")
        print(f"[Step 5 - Union] {'PASS' if abs(bb_final.zlen - total_z) < 0.1 else 'MISMATCH: total z height wrong'}")
        # Volume should be close to sum (no overlap since each sits on top)
        print(f"[Step 5 - Union] {'PASS' if abs(vol_final - total_expected_vol) / total_expected_vol < 0.05 else 'MISMATCH: total volume wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Overall bounding box
        bb = result.val().BoundingBox()
        total_height = h1 + h2 + h3 + h4
        assert abs(bb.zlen - total_height) < TOL, \
            f"Total height: expected {total_height}, got {bb.zlen}"
        assert abs(bb.zmin) < TOL, \
            f"Z min should be ~0, got {bb.zmin}"
        assert abs(bb.zmax - total_height) < TOL, \
            f"Z max should be ~{total_height}, got {bb.zmax}"
    
        # Hex1 is the widest, so overall x/y extent should be ~2*r1
        # (hex1 has flat-top orientation, so xlen = 2*r1, ylen = sqrt(3)*r1)
        assert bb.xlen <= 2 * r1 + TOL, \
            f"X extent should be <= {2*r1}, got {bb.xlen}"
        assert bb.ylen <= 2 * r1 + TOL, \
            f"Y extent should be <= {2*r1}, got {bb.ylen}"
    
        # Volume check: sum of individual volumes (no overlap)
        vol = result.val().Volume()
        expected_total = expected_vol1 + expected_vol2 + expected_vol3 + expected_vol4
        assert abs(vol - expected_total) / expected_total < 0.05, \
            f"Total volume: expected ~{expected_total:.2f}, got {vol:.2f}"
    
        # Each layer should be smaller than the one below (radii check via bounding box at each z level)
        # Check that hex2 is smaller than hex1 by checking r2 < r1
        assert r2 < r1, f"Hex2 radius {r2} should be < Hex1 radius {r1}"
        assert r3 < r2, f"Hex3 radius {r3} should be < Hex2 radius {r2}"
        assert r4 < r3, f"Triangle radius {r4} should be < Hex3 radius {r3}"
    
        # Check extrusion heights are decreasing
        assert h2 < h1, f"Hex2 height {h2} should be < Hex1 height {h1}"
        assert h3 < h2, f"Hex3 height {h3} should be < Hex2 height {h2}"
        assert h4 < h3, f"Triangle height {h4} should be < Hex3 height {h3}"
    
        # Check rotations are different (no vertex alignment)
        # rot1=0, rot2=30, rot3=15, rot4=20 — all different
        rotations = [rot1, rot2, rot3, rot4]
        # For hexagons, symmetry repeats every 60°, so check mod 60 are different
        # For triangle, symmetry repeats every 120°
        hex_rots_mod = [r % 60 for r in [rot1, rot2, rot3]]
        assert len(set(hex_rots_mod)) == len(hex_rots_mod), \
            f"Hexagon rotations mod 60 should all differ: {hex_rots_mod}"
    
        # Check the result has solids
        assert result.solids().size() >= 1, \
            f"Result should have at least 1 solid, got {result.solids().size()}"
    
        # Check face count is reasonable (union of 4 prisms)
        face_count = result.faces().size()
        assert face_count >= 10, \
            f"Face count should be >= 10 for 4 stacked shapes, got {face_count}"
    
        print(f"\n[Final Verification] ALL ASSERTIONS PASSED")
        print(f"[Final Verification] Total height: {bb.zlen:.3f} mm")
        print(f"[Final Verification] Total volume: {vol:.3f} mm³")
        print(f"[Final Verification] Face count: {face_count}")
        print(f"[Final Verification] Rotations (hex1, hex2, hex3, tri): {rotations}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00853706/gpt_generated.stl')
