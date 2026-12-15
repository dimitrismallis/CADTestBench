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
        base   = 1.04094
        height = 0.465517
        depth  = 0.75
    
        # --- Step 1: Create the right triangle profile ---
        # Vertices: (0,0), (base, 0), (0, height)
        # We draw the closed wire manually using lineTo / close
        triangle = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = triangle.vals()[0]
        print(f"[Step 1 - Triangle wire] Type: {type(wire)}")
        print(f"[Step 1 - Triangle wire] Number of wires on stack: {triangle.size()}")
        # Check bounding box of the wire
        bb = wire.BoundingBox()
        print(f"[Step 1 - Triangle wire] BoundingBox: x=[{bb.xmin:.5f}, {bb.xmax:.5f}], y=[{bb.ymin:.5f}, {bb.ymax:.5f}]")
        print(f"[Step 1 - Triangle wire] xlen={bb.xlen:.5f} (expected {base:.5f}), ylen={bb.ylen:.5f} (expected {height:.5f})")
        print(f"[Step 1 - Triangle wire] {'PASS' if abs(bb.xlen - base) < 0.001 and abs(bb.ylen - height) < 0.001 else 'MISMATCH: wire dimensions wrong'}")
    
        # --- Step 2: Extrude the triangle to form a 3D prism ---
        result = triangle.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        print(f"[Step 2 - Extruded prism] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Extruded prism] Expected: x={base:.5f}, y={height:.5f}, z={depth:.5f}")
        vol = result.val().Volume()
        expected_vol = 0.5 * base * height * depth
        print(f"[Step 2 - Extruded prism] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        face_count = result.faces().size()
        print(f"[Step 2 - Extruded prism] Face count: {face_count} (expected: 5 for triangular prism)")
        print(f"[Step 2 - Extruded prism] BBox PASS: {'PASS' if abs(bb2.xlen - base) < 0.001 and abs(bb2.ylen - height) < 0.001 and abs(bb2.zlen - depth) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extruded prism] Volume PASS: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extruded prism] Face count PASS: {'PASS' if face_count == 5 else 'MISMATCH'}")
    
        # --- Debug: Face types ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extruded prism] Planar faces: {planar_faces} (expected: 5)")
        edges_count = result.edges().size()
        print(f"[Step 2 - Extruded prism] Edge count: {edges_count} (expected: 9 for triangular prism)")
        vertices_count = result.vertices().size()
        print(f"[Step 2 - Extruded prism] Vertex count: {vertices_count} (expected: 6 for triangular prism)")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
    
        assert abs(bb_f.xlen - base) < TOL, \
            f"X dimension: expected {base}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - height) < TOL, \
            f"Y dimension: expected {height}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - depth) < TOL, \
            f"Z dimension: expected {depth}, got {bb_f.zlen}"
    
        actual_vol = result.val().Volume()
        expected_vol_final = 0.5 * base * height * depth
        assert abs(actual_vol - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {actual_vol:.6f}"
    
        assert result.faces().size() == 5, \
            f"Face count: expected 5, got {result.faces().size()}"
    
        assert result.faces("%Plane").size() == 5, \
            f"Planar face count: expected 5, got {result.faces('%Plane').size()}"
    
        assert result.edges().size() == 9, \
            f"Edge count: expected 9, got {result.edges().size()}"
    
        assert result.vertices().size() == 6, \
            f"Vertex count: expected 6, got {result.vertices().size()}"
    
        # Verify the right-angle corner exists at origin (z=0 and z=depth)
        solid = result.val()
        assert solid.isInside((0.001, 0.001, 0.001)), \
            "Point near right-angle corner should be inside the solid"
        assert not solid.isInside((base, height, depth / 2)), \
            "Point at hypotenuse corner should be outside the solid"
    
        print("\n[Final verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00006136/gpt_generated.stl')
