import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        side = 0.02812   # length and width of the square
        height = 0.75    # extrusion height
    
        # --- Step 1: Create square profile on XY plane ---
        result = cq.Workplane("XY").rect(side, side)
    
        # --- Debug: Step 1 ---
        wire_count = result.size()
        print(f"[Step 1 - Square Profile] Stack size (wires): {wire_count}")
        print(f"[Step 1 - Square Profile] Expected: 1 pending wire on stack")
        print(f"[Step 1 - Square Profile] {'PASS' if wire_count == 1 else 'MISMATCH: expected 1 wire'}")
    
        # --- Step 2: Extrude the square profile by 0.75 units ---
        result = result.extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = side * side * height
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
    
        print(f"\n[Step 2 - Extrusion] BoundingBox:")
        print(f"  xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, xlen={bb.xlen:.6f}  (expected xlen={side:.6f})")
        print(f"  ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, ylen={bb.ylen:.6f}  (expected ylen={side:.6f})")
        print(f"  zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}, zlen={bb.zlen:.6f}  (expected zlen={height:.6f})")
        print(f"[Step 2 - Extrusion] Volume: {vol:.8f}  (expected {expected_vol:.8f})")
        print(f"[Step 2 - Extrusion] Faces: {face_count}  (expected 6 for a box)")
        print(f"[Step 2 - Extrusion] Edges: {edge_count}  (expected 12 for a box)")
        print(f"[Step 2 - Extrusion] Vertices: {vertex_count}  (expected 8 for a box)")
    
        x_ok = abs(bb.xlen - side) < 1e-5
        y_ok = abs(bb.ylen - side) < 1e-5
        z_ok = abs(bb.zlen - height) < 1e-5
        vol_ok = abs(vol - expected_vol) / expected_vol < 0.001
        print(f"[Step 2 - Extrusion] xlen check: {'PASS' if x_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrusion] ylen check: {'PASS' if y_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrusion] zlen check: {'PASS' if z_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrusion] volume check: {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrusion] face count check: {'PASS' if face_count == 6 else 'MISMATCH'}")
        print(f"[Step 2 - Extrusion] edge count check: {'PASS' if edge_count == 12 else 'MISMATCH'}")
        print(f"[Step 2 - Extrusion] vertex count check: {'PASS' if vertex_count == 8 else 'MISMATCH'}")
    
        # --- Debug: Center of mass ---
        center = cq.Shape.centerOfMass(result.val())
        # Extrusion from XY plane goes from z=0 to z=height (or z=-height/2 to z=height/2 depending on CQ version)
        # We observe the actual zmin and zmax from bounding box
        expected_cz = (bb.zmin + bb.zmax) / 2.0
        print(f"\n[Step 2 - Center of Mass] Center: ({center.x:.6f}, {center.y:.6f}, {center.z:.6f})")
        print(f"[Step 2 - Center of Mass] Expected approx: (0.0, 0.0, {expected_cz:.6f})")
        cx_ok = abs(center.x) < 1e-5
        cy_ok = abs(center.y) < 1e-5
        cz_ok = abs(center.z - expected_cz) < 1e-5
        print(f"[Step 2 - Center of Mass] {'PASS' if cx_ok and cy_ok and cz_ok else 'MISMATCH: center wrong'}")
    
        # --- Debug: Top and bottom face checks ---
        top_face_zmax = result.faces(">Z").val().BoundingBox().zmax
        bot_face_zmin = result.faces("<Z").val().BoundingBox().zmin
        print(f"\n[Step 2 - Faces] Top face zmax: {top_face_zmax:.6f}  (expected {bb.zmax:.6f})")
        print(f"[Step 2 - Faces] Bottom face zmin: {bot_face_zmin:.6f}  (expected {bb.zmin:.6f})")
        print(f"[Step 2 - Faces] Top face check: {'PASS' if abs(top_face_zmax - bb.zmax) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 2 - Faces] Bottom face check: {'PASS' if abs(bot_face_zmin - bb.zmin) < 1e-5 else 'MISMATCH'}")
    
        # --- Debug: isInside checks ---
        mid_z = (bb.zmin + bb.zmax) / 2.0
        inside_pt = (0.0, 0.0, mid_z)
        outside_pt = (1.0, 1.0, 1.0)
        inside_check = result.val().isInside(inside_pt)
        outside_check = result.val().isInside(outside_pt)
        print(f"\n[Step 2 - isInside] Point {inside_pt} inside: {inside_check}  (expected True)")
        print(f"[Step 2 - isInside] Point {outside_pt} inside: {outside_check}  (expected False)")
        print(f"[Step 2 - isInside] {'PASS' if inside_check and not outside_check else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-5
        bb = result.val().BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - side) < TOL, \
            f"X dimension: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, \
            f"Y dimension: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z dimension (extrusion height): expected {height}, got {bb.zlen}"
    
        # Volume
        expected_vol = side * side * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.001, \
            f"Volume: expected {expected_vol:.8f}, got {actual_vol:.8f}"
    
        # Topology: a simple extruded square is a box → 6 faces, 12 edges, 8 vertices
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # All faces should be planar (no cylinders)
        assert result.faces("%Plane").size() == 6, \
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # Center of mass should be at (0, 0, mid_z) since rect is centered in XY
        center = cq.Shape.centerOfMass(result.val())
        mid_z = (bb.zmin + bb.zmax) / 2.0
        assert abs(center.x) < TOL, \
            f"Center of mass X: expected 0.0, got {center.x}"
        assert abs(center.y) < TOL, \
            f"Center of mass Y: expected 0.0, got {center.y}"
        assert abs(center.z - mid_z) < TOL, \
            f"Center of mass Z: expected {mid_z}, got {center.z}"
    
        # Top face at bb.zmax, bottom face at bb.zmin
        assert abs(result.faces(">Z").val().BoundingBox().zmax - bb.zmax) < TOL, \
            f"Top face Z: expected {bb.zmax}, got {result.faces('>Z').val().BoundingBox().zmax}"
        assert abs(result.faces("<Z").val().BoundingBox().zmin - bb.zmin) < TOL, \
            f"Bottom face Z: expected {bb.zmin}, got {result.faces('<Z').val().BoundingBox().zmin}"
    
        # Total Z span equals height
        assert abs(bb.zmax - bb.zmin - height) < TOL, \
            f"Z span: expected {height}, got {bb.zmax - bb.zmin}"
    
        # isInside check: center of the solid should be inside
        mid_z = (bb.zmin + bb.zmax) / 2.0
        assert result.val().isInside((0.0, 0.0, mid_z)), \
            f"Center point (0,0,{mid_z}) should be inside the solid"
    
        # isInside check: a point far outside should NOT be inside
        assert not result.val().isInside((1.0, 1.0, 1.0)), \
            "Point (1,1,1) should be outside the solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00008835/gpt_generated.stl')
