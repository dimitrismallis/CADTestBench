import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        TOL = 0.001
    
        # --- Parameters ---
        # Hexagon 1 (base)
        hex1_side = 1.15342
        hex1_height = 0.249723
        hex1_rot = 0.0  # degrees rotation
    
        # Hexagon 2
        hex2_side = 0.865066
        hex2_height = 0.199778
        hex2_rot = 15.0  # rotated 15° to avoid vertex alignment
    
        # Hexagon 3
        hex3_side = 0.576711
        hex3_height = 0.099889
        hex3_rot = 30.0  # rotated 30°
    
        # Triangle (3-sided polygon)
        tri_radius = 0.228054
        tri_height = 0.079911
        tri_rot = 45.0  # rotated 45°
    
        # Cumulative Z heights
        z0 = 0.0
        z1 = z0 + hex1_height   # top of hex1
        z2 = z1 + hex2_height   # top of hex2
        z3 = z2 + hex3_height   # top of hex3
        z4 = z3 + tri_height    # top of triangle
    
        total_height = z4
        print(f"[Params] Total height: {total_height:.6f}")
        print(f"[Params] z1={z1:.6f}, z2={z2:.6f}, z3={z3:.6f}, z4={z4:.6f}")
    
        # --- Step 1: Base hexagon ---
        # polygon(nSides, diameter) where diameter = 2 * circumradius = 2 * side_length for regular hexagon
        hex1_diam = 2.0 * hex1_side
        result = (
            cq.Workplane("XY")
            .polygon(6, hex1_diam)
            .extrude(hex1_height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        # Expected volume: area of regular hexagon * height
        # Area = (3*sqrt(3)/2) * side^2
        hex1_area = (3 * math.sqrt(3) / 2) * hex1_side ** 2
        expected_vol1 = hex1_area * hex1_height
        print(f"[Step 1 - Hex1] BoundingBox: x={bb1.xlen:.5f}, y={bb1.ylen:.5f}, z={bb1.zlen:.5f}")
        print(f"[Step 1 - Hex1] Expected z: {hex1_height:.6f}")
        print(f"[Step 1 - Hex1] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Hex1] Faces: {result.faces().size()}")
        print(f"[Step 1 - Hex1] {'PASS' if abs(bb1.zlen - hex1_height) < TOL else 'MISMATCH: z height wrong'}")
        print(f"[Step 1 - Hex1] {'PASS' if abs(vol1 - expected_vol1) / expected_vol1 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 2: Second hexagon on top of first, rotated 15° ---
        hex2_diam = 2.0 * hex2_side
        hex2 = (
            cq.Workplane(cq.Plane(origin=(0, 0, z1), xDir=(1, 0, 0), normal=(0, 0, 1)))
            .transformed(rotate=cq.Vector(0, 0, hex2_rot))
            .polygon(6, hex2_diam)
            .extrude(hex2_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = hex2.val().BoundingBox()
        vol2 = hex2.val().Volume()
        hex2_area = (3 * math.sqrt(3) / 2) * hex2_side ** 2
        expected_vol2 = hex2_area * hex2_height
        print(f"[Step 2 - Hex2] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Hex2] zmin={bb2.zmin:.5f}, zmax={bb2.zmax:.5f}")
        print(f"[Step 2 - Hex2] Expected zmin={z1:.6f}, zmax={z2:.6f}")
        print(f"[Step 2 - Hex2] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Hex2] {'PASS' if abs(bb2.zmin - z1) < TOL and abs(bb2.zmax - z2) < TOL else 'MISMATCH: z position wrong'}")
        print(f"[Step 2 - Hex2] {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Third hexagon on top of second, rotated 30° ---
        hex3_diam = 2.0 * hex3_side
        hex3 = (
            cq.Workplane(cq.Plane(origin=(0, 0, z2), xDir=(1, 0, 0), normal=(0, 0, 1)))
            .transformed(rotate=cq.Vector(0, 0, hex3_rot))
            .polygon(6, hex3_diam)
            .extrude(hex3_height)
        )
    
        # --- Debug: Step 3 ---
        bb3 = hex3.val().BoundingBox()
        vol3 = hex3.val().Volume()
        hex3_area = (3 * math.sqrt(3) / 2) * hex3_side ** 2
        expected_vol3 = hex3_area * hex3_height
        print(f"[Step 3 - Hex3] BoundingBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - Hex3] zmin={bb3.zmin:.5f}, zmax={bb3.zmax:.5f}")
        print(f"[Step 3 - Hex3] Expected zmin={z2:.6f}, zmax={z3:.6f}")
        print(f"[Step 3 - Hex3] Volume: {vol3:.6f}, Expected: {expected_vol3:.6f}")
        print(f"[Step 3 - Hex3] {'PASS' if abs(bb3.zmin - z2) < TOL and abs(bb3.zmax - z3) < TOL else 'MISMATCH: z position wrong'}")
        print(f"[Step 3 - Hex3] {'PASS' if abs(vol3 - expected_vol3) / expected_vol3 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 4: Triangle on top of third hexagon, rotated 45° ---
        tri_diam = 2.0 * tri_radius
        tri = (
            cq.Workplane(cq.Plane(origin=(0, 0, z3), xDir=(1, 0, 0), normal=(0, 0, 1)))
            .transformed(rotate=cq.Vector(0, 0, tri_rot))
            .polygon(3, tri_diam)
            .extrude(tri_height)
        )
    
        # --- Debug: Step 4 ---
        bb4 = tri.val().BoundingBox()
        vol4 = tri.val().Volume()
        # Area of equilateral triangle with circumradius R: A = (3*sqrt(3)/4) * (R*sqrt(3))^2 = (9*sqrt(3)/4)*R^2
        # Actually for polygon(3, diam): circumradius = diam/2 = tri_radius
        # side = tri_radius * sqrt(3)
        tri_side = tri_radius * math.sqrt(3)
        tri_area = (math.sqrt(3) / 4) * tri_side ** 2
        expected_vol4 = tri_area * tri_height
        print(f"[Step 4 - Triangle] BoundingBox: x={bb4.xlen:.5f}, y={bb4.ylen:.5f}, z={bb4.zlen:.5f}")
        print(f"[Step 4 - Triangle] zmin={bb4.zmin:.5f}, zmax={bb4.zmax:.5f}")
        print(f"[Step 4 - Triangle] Expected zmin={z3:.6f}, zmax={z4:.6f}")
        print(f"[Step 4 - Triangle] Volume: {vol4:.6f}, Expected: {expected_vol4:.6f}")
        print(f"[Step 4 - Triangle] {'PASS' if abs(bb4.zmin - z3) < TOL and abs(bb4.zmax - z4) < TOL else 'MISMATCH: z position wrong'}")
        print(f"[Step 4 - Triangle] {'PASS' if abs(vol4 - expected_vol4) / expected_vol4 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 5: Union all parts ---
        result = result.union(hex2).union(hex3).union(tri)
    
        # --- Debug: Step 5 ---
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
        total_vol = expected_vol1 + expected_vol2 + expected_vol3 + expected_vol4
        print(f"[Step 5 - Union] BoundingBox: x={bb_final.xlen:.5f}, y={bb_final.ylen:.5f}, z={bb_final.zlen:.5f}")
        print(f"[Step 5 - Union] zmin={bb_final.zmin:.5f}, zmax={bb_final.zmax:.5f}")
        print(f"[Step 5 - Union] Expected total z: {total_height:.6f}")
        print(f"[Step 5 - Union] Volume: {vol_final:.6f}, Expected approx: {total_vol:.6f}")
        print(f"[Step 5 - Union] Faces: {result.faces().size()}")
        print(f"[Step 5 - Union] {'PASS' if abs(bb_final.zlen - total_height) < TOL else 'MISMATCH: total height wrong'}")
        print(f"[Step 5 - Union] {'PASS' if abs(vol_final - total_vol) / total_vol < 0.02 else 'MISMATCH: total volume wrong'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Overall height check
        assert abs(bb.zlen - total_height) < TOL, \
            f"Total height: expected {total_height:.6f}, got {bb.zlen:.6f}"
    
        # zmin should be 0 (base at XY plane)
        assert abs(bb.zmin) < TOL, \
            f"zmin: expected 0, got {bb.zmin:.6f}"
    
        # zmax should equal total height
        assert abs(bb.zmax - total_height) < TOL, \
            f"zmax: expected {total_height:.6f}, got {bb.zmax:.6f}"
    
        # Volume should be approximately sum of individual volumes (no overlap since stacked)
        assert abs(vol - total_vol) / total_vol < 0.02, \
            f"Total volume: expected ~{total_vol:.6f}, got {vol:.6f}"
    
        # The widest extent should be from hex1 (largest shape)
        hex1_flat_to_flat = hex1_side * math.sqrt(3)  # flat-to-flat distance
        hex1_vertex_to_vertex = 2 * hex1_side          # vertex-to-vertex = diameter
        assert bb.xlen <= hex1_vertex_to_vertex + TOL, \
            f"X extent: expected <= {hex1_vertex_to_vertex:.5f}, got {bb.xlen:.5f}"
        assert bb.ylen <= hex1_vertex_to_vertex + TOL, \
            f"Y extent: expected <= {hex1_vertex_to_vertex:.5f}, got {bb.ylen:.5f}"
    
        # Should have multiple solids unioned into one
        assert result.solids().size() == 1, \
            f"Expected 1 solid after union, got {result.solids().size()}"
    
        # Face count: each layer contributes top + bottom + side faces
        # hex1: 2 + 6 = 8, hex2: 2 + 6 = 8, hex3: 2 + 6 = 8, tri: 2 + 3 = 5
        # After union, some faces merge, but total should be > 20
        face_count = result.faces().size()
        print(f"[Final] Face count: {face_count}")
        assert face_count >= 20, \
            f"Face count: expected >= 20, got {face_count}"
    
        print(f"[Final] All assertions PASSED")
        print(f"[Final] Total height: {bb.zlen:.6f}")
        print(f"[Final] Total volume: {vol:.6f}")
        print(f"[Final] Face count: {face_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00853706/gpt_generated.stl')
