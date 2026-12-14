import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        base = 0.20312
        height = 0.20312
        extrude_h = 0.75
    
        # --- Step 1: Create right triangle profile and extrude ---
        # Triangle vertices: (0,0), (base,0), (0,height)
        # Using lineTo to draw the profile, then extrude
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = 0.5 * base * height * extrude_h
        face_count = result.faces().size()
        print(f"[Step 1 - Triangle Prism] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Triangle Prism] Expected BBox: x={base:.5f}, y={height:.5f}, z={extrude_h:.5f}")
        print(f"[Step 1 - Triangle Prism] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Triangle Prism] Face count: {face_count} (expected 5 for triangular prism)")
        print(f"[Step 1 - Triangle Prism] BBox PASS" if (
            abs(bb.xlen - base) < 0.001 and
            abs(bb.ylen - height) < 0.001 and
            abs(bb.zlen - extrude_h) < 0.001
        ) else "[Step 1 - Triangle Prism] BBox MISMATCH")
        print(f"[Step 1 - Triangle Prism] Volume {'PASS' if abs(vol - expected_vol) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Triangle Prism] Faces {'PASS' if face_count == 5 else 'MISMATCH'}")
    
        # --- Step 2: Rotate -90 degrees around Y-axis ---
        # Rotation around Y by -90°: (x,y,z) -> (-z, y, x)
        # We rotate about the Y axis passing through the origin
        result = result.rotate((0, 0, 0), (0, 1, 0), -90)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        face_count2 = result.faces().size()
        # After -90° around Y: original x∈[0,base], y∈[0,height], z∈[0,extrude_h]
        # x' = -z ∈ [-extrude_h, 0], y' = y ∈ [0, height], z' = x ∈ [0, base]
        expected_xlen = extrude_h
        expected_ylen = height
        expected_zlen = base
        print(f"[Step 2 - Rotated] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Rotated] Expected BBox: x={expected_xlen:.5f}, y={expected_ylen:.5f}, z={expected_zlen:.5f}")
        print(f"[Step 2 - Rotated] Volume: {vol2:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 2 - Rotated] Face count: {face_count2} (expected 5)")
        print(f"[Step 2 - Rotated] BBox {'PASS' if abs(bb2.xlen - expected_xlen) < 0.001 and abs(bb2.ylen - expected_ylen) < 0.001 and abs(bb2.zlen - expected_zlen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Rotated] Volume {'PASS' if abs(vol2 - expected_vol) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Rotated] Faces {'PASS' if face_count2 == 5 else 'MISMATCH'}")
        print(f"[Step 2 - Rotated] xmin={bb2.xmin:.5f}, xmax={bb2.xmax:.5f}")
        print(f"[Step 2 - Rotated] ymin={bb2.ymin:.5f}, ymax={bb2.ymax:.5f}")
        print(f"[Step 2 - Rotated] zmin={bb2.zmin:.5f}, zmax={bb2.zmax:.5f}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
        expected_vol_f = 0.5 * base * height * extrude_h
    
        # Bounding box after -90° Y rotation: xlen=0.75, ylen=0.20312, zlen=0.20312
        assert abs(bb_f.xlen - extrude_h) < TOL, \
            f"Final xlen: expected {extrude_h}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - height) < TOL, \
            f"Final ylen: expected {height}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - base) < TOL, \
            f"Final zlen: expected {base}, got {bb_f.zlen}"
    
        # Volume must be preserved after rotation
        assert abs(vol_f - expected_vol_f) < TOL, \
            f"Final volume: expected {expected_vol_f:.6f}, got {vol_f:.6f}"
    
        # Face count: triangular prism has 5 faces (2 triangles + 3 rectangles)
        assert result.faces().size() == 5, \
            f"Face count: expected 5, got {result.faces().size()}"
    
        # The object should have 2 triangular (planar) end faces and 3 rectangular planar faces
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 5, \
            f"Planar face count: expected 5, got {planar_faces}"
    
        # Edge count: triangular prism has 9 edges
        edge_count = result.edges().size()
        assert edge_count == 9, \
            f"Edge count: expected 9, got {edge_count}"
    
        # Vertex count: triangular prism has 6 vertices
        vertex_count = result.vertices().size()
        assert vertex_count == 6, \
            f"Vertex count: expected 6, got {vertex_count}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00001977/gpt_generated.stl')
