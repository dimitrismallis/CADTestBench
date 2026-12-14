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
        length = 0.375    # full length along X
        width  = 0.11438  # full width along Y
        height = 0.75     # extrusion height along Z
    
        half_l = length / 2   # 0.1875
        half_w = width  / 2   # 0.05719
    
        # --- Step 1: Draw the rhombus profile as a closed wire on XY plane ---
        # Vertices: left -> top -> right -> bottom -> close
        rhombus = (
            cq.Workplane("XY")
            .moveTo(-half_l, 0)
            .lineTo(0, half_w)
            .lineTo(half_l, 0)
            .lineTo(0, -half_w)
            .close()
        )
    
        # --- Debug: Step 1 ---
        # The wire is pending; check the workplane stack
        wire_count = rhombus.size()
        print(f"[Step 1 - Rhombus wire] Stack size: {wire_count}")
        print(f"[Step 1 - Rhombus wire] half_l={half_l:.5f}, half_w={half_w:.5f}")
        print(f"[Step 1 - Rhombus wire] Expected vertices: (-{half_l},0), (0,{half_w}), ({half_l},0), (0,-{half_w})")
    
        # --- Step 2: Extrude the rhombus profile to height 0.75 ---
        result = rhombus.extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox:")
        print(f"  xlen={bb.xlen:.5f} (expected {length:.5f})")
        print(f"  ylen={bb.ylen:.5f} (expected {width:.5f})")
        print(f"  zlen={bb.zlen:.5f} (expected {height:.5f})")
        print(f"  xmin={bb.xmin:.5f}, xmax={bb.xmax:.5f}")
        print(f"  ymin={bb.ymin:.5f}, ymax={bb.ymax:.5f}")
        print(f"  zmin={bb.zmin:.5f}, zmax={bb.zmax:.5f}")
    
        vol = result.val().Volume()
        # Rhombus area = (d1 * d2) / 2 where d1=length, d2=width
        rhombus_area = (length * width) / 2
        expected_vol = rhombus_area * height
        print(f"\n[Step 2 - Extrude] Volume: {vol:.6f}")
        print(f"[Step 2 - Extrude] Expected volume: {expected_vol:.6f}")
        print(f"[Step 2 - Extrude] Volume PASS/MISMATCH: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"\n[Step 2 - Extrude] Face count: {face_count} (expected 6 for rhombus prism: 4 side faces + 2 end faces)")
        print(f"[Step 2 - Extrude] Face count PASS/MISMATCH: {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        edge_count = result.edges().size()
        print(f"[Step 2 - Extrude] Edge count: {edge_count} (expected 12 for rhombus prism)")
        print(f"[Step 2 - Extrude] Edge count PASS/MISMATCH: {'PASS' if edge_count == 12 else 'MISMATCH'}")
    
        vertex_count = result.vertices().size()
        print(f"[Step 2 - Extrude] Vertex count: {vertex_count} (expected 8 for rhombus prism)")
        print(f"[Step 2 - Extrude] Vertex count PASS/MISMATCH: {'PASS' if vertex_count == 8 else 'MISMATCH'}")
    
        # Check planar faces (all 6 should be planar for a prism)
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected 6)")
        print(f"[Step 2 - Extrude] Planar faces PASS/MISMATCH: {'PASS' if planar_faces == 6 else 'MISMATCH'}")
    
        # Check top and bottom faces
        top_face_count = result.faces(">Z").size()
        bot_face_count = result.faces("<Z").size()
        print(f"[Step 2 - Extrude] Top face count (>Z): {top_face_count} (expected 1)")
        print(f"[Step 2 - Extrude] Bottom face count (<Z): {bot_face_count} (expected 1)")
    
        # Check center of mass
        com = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 2 - Extrude] Center of mass: ({com.x:.5f}, {com.y:.5f}, {com.z:.5f})")
        print(f"[Step 2 - Extrude] Expected CoM: (0.0, 0.0, {height/2:.5f})")
        com_pass = (abs(com.x) < 0.001 and abs(com.y) < 0.001 and abs(com.z - height/2) < 0.001)
        print(f"[Step 2 - Extrude] CoM PASS/MISMATCH: {'PASS' if com_pass else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width)  < TOL, f"Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen}"
    
        # Bounding box centering (rhombus centered at origin in XY, extruded from Z=0 to Z=height)
        assert abs(bb.xmin + half_l) < TOL, f"xmin: expected {-half_l}, got {bb.xmin}"
        assert abs(bb.xmax - half_l) < TOL, f"xmax: expected {half_l}, got {bb.xmax}"
        assert abs(bb.ymin + half_w) < TOL, f"ymin: expected {-half_w}, got {bb.ymin}"
        assert abs(bb.ymax - half_w) < TOL, f"ymax: expected {half_w}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0)    < TOL, f"zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"zmax: expected {height}, got {bb.zmax}"
    
        # Volume check
        rhombus_area = (length * width) / 2
        expected_vol = rhombus_area * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Topology checks
        assert result.faces().size()    == 6,  f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size()    == 12, f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8,  f"Vertex count: expected 8, got {result.vertices().size()}"
        assert result.faces("%Plane").size() == 6, \
            f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # Center of mass
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL,                  f"CoM X: expected 0.0, got {com.x}"
        assert abs(com.y) < TOL,                  f"CoM Y: expected 0.0, got {com.y}"
        assert abs(com.z - height/2) < TOL,       f"CoM Z: expected {height/2}, got {com.z}"
    
        # Point inside check — center of the solid should be inside
        center_point = (0.0, 0.0, height / 2)
        assert result.val().isInside(center_point), \
            f"Center point {center_point} should be inside the solid"
    
        # Point outside check — corner of bounding box should be outside
        outside_point = (half_l + 0.01, 0.0, height / 2)
        assert not result.val().isInside(outside_point), \
            f"Point {outside_point} should be outside the solid"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00038438/gpt_generated.stl')
