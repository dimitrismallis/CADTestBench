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
        length   = 0.75
        width    = 0.40
        height   = 0.2375
        hole_dia = 0.11875
        hole_rad = hole_dia / 2.0  # 0.059375
    
        # --- Step 1: Create rectangular box (centered at origin) ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol_box = length * width * height
        print(f"[Step 1 - Box] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Box] Expected:    x={length:.6f}, y={width:.6f}, z={height:.6f}")
        print(f"[Step 1 - Box] Volume: {result.val().Volume():.6f} (expected: {vol_box:.6f})")
        print(f"[Step 1 - Box] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Box] BBox center Z: {result.val().CenterOfBoundBox().z:.6f} (expected: 0.0, box is centered)")
        print(f"[Step 1 - Box] {'PASS' if abs(bb.xlen - length) < 1e-4 and abs(bb.ylen - width) < 1e-4 and abs(bb.zlen - height) < 1e-4 else 'MISMATCH: box dimensions wrong'}")
    
        # --- Step 2: Add circular through-hole at center ---
        result = (
            result
            .faces(">Z")
            .workplane()
            .hole(hole_dia)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol_hole = math.pi * (hole_rad ** 2) * height
        vol_expected = vol_box - vol_hole
        cyl_faces = result.faces("%Cylinder").size()
        actual_vol = result.val().Volume()
        center = result.val().CenterOfBoundBox()
        print(f"[Step 2 - Hole] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Hole] Volume: {actual_vol:.6f} (expected: ~{vol_expected:.6f})")
        print(f"[Step 2 - Hole] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 2 - Hole] Total faces: {result.faces().size()} (expected: 7)")
        print(f"[Step 2 - Hole] BBox center: x={center.x:.6f}, y={center.y:.6f}, z={center.z:.6f} (expected: 0, 0, 0)")
        print(f"[Step 2 - Hole] Volume PASS: {abs(actual_vol - vol_expected) / vol_expected < 0.01}")
        print(f"[Step 2 - Hole] Cylinder PASS: {cyl_faces == 1}")
    
        # Check circular edges for hole diameter
        circ_edges = result.edges("%Circle").vals()
        print(f"[Step 2 - Hole] Circular edges: {len(circ_edges)} (expected: 2)")
        for i, edge in enumerate(circ_edges):
            ebb = edge.BoundingBox()
            measured_dia = max(ebb.xlen, ebb.ylen)
            print(f"[Step 2 - Hole] Circular edge {i} diameter: {measured_dia:.6f} (expected: {hole_dia:.6f})")
    
        # --- Final object verification ---
        TOL = 1e-4
    
        # Bounding box dimensions
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb_final.zlen}"
    
        # Volume: box minus cylinder hole
        vol_box_actual  = length * width * height
        vol_hole_actual = math.pi * (hole_rad ** 2) * height
        vol_expected_final = vol_box_actual - vol_hole_actual
        actual_vol_final = result.val().Volume()
        assert abs(actual_vol_final - vol_expected_final) / vol_expected_final < 0.01, \
            f"Volume: expected ~{vol_expected_final:.6f}, got {actual_vol_final:.6f}"
    
        # Cylindrical face (the hole wall)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Total face count: 6 (box) + 1 (cylinder wall) = 7
        # (top and bottom faces become annular rings, still count as 1 face each)
        total_faces = result.faces().size()
        assert total_faces == 7, \
            f"Total faces: expected 7, got {total_faces}"
    
        # Bounding box center: box is centered at origin, so center should be (0, 0, 0)
        center_final = result.val().CenterOfBoundBox()
        assert abs(center_final.x) < TOL, \
            f"Center X: expected 0, got {center_final.x}"
        assert abs(center_final.y) < TOL, \
            f"Center Y: expected 0, got {center_final.y}"
        assert abs(center_final.z) < TOL, \
            f"Center Z: expected 0, got {center_final.z}"
    
        # Hole diameter check via circular edges
        circ_edges_final = result.edges("%Circle").vals()
        assert len(circ_edges_final) == 2, \
            f"Circular edges: expected 2, got {len(circ_edges_final)}"
        for edge in circ_edges_final:
            edge_bb = edge.BoundingBox()
            measured_dia = max(edge_bb.xlen, edge_bb.ylen)
            assert abs(measured_dia - hole_dia) < TOL, \
                f"Hole diameter: expected {hole_dia}, got {measured_dia}"
    
        print("[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670334/gpt_generated.stl')
