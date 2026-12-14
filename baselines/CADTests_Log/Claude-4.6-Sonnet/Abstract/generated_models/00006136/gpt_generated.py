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
        # --- Step 1: Define the right triangle profile and close it ---
        # Right angle at origin, legs: 40mm along X, 30mm along Y
        # Vertices: (0,0), (40,0), (0,30)
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(40, 0)
            .lineTo(0, 30)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_count = result.wires().size()
        print(f"[Step 1 - Triangle Profile] Wire count: {wire_count} (expected: 1)")
        print(f"[Step 1 - Triangle Profile] Edge count on wire: {result.edges().size()} (expected: 3)")
        print(f"[Step 1 - Triangle Profile] {'PASS' if wire_count == 1 else 'MISMATCH: wire count wrong'}")
        print(f"[Step 1 - Triangle Profile] {'PASS' if result.edges().size() == 3 else 'MISMATCH: edge count wrong'}")
    
        # --- Step 2: Extrude the triangle profile by 20mm ---
        result = result.extrude(20)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected BBox: x=40.00, y=30.00, z=20.00")
        print(f"[Step 2 - Extrude] xlen PASS" if abs(bb.xlen - 40) < 0.01 else "[Step 2 - Extrude] xlen MISMATCH")
        print(f"[Step 2 - Extrude] ylen PASS" if abs(bb.ylen - 30) < 0.01 else "[Step 2 - Extrude] ylen MISMATCH")
        print(f"[Step 2 - Extrude] zlen PASS" if abs(bb.zlen - 20) < 0.01 else "[Step 2 - Extrude] zlen MISMATCH")
    
        vol = result.val().Volume()
        expected_vol = 0.5 * 40 * 30 * 20  # = 12000
        print(f"[Step 2 - Extrude] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) < 0.1 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 5)")
        print(f"[Step 2 - Extrude] Faces {'PASS' if face_count == 5 else 'MISMATCH'}")
    
        edge_count = result.edges().size()
        print(f"[Step 2 - Extrude] Edge count: {edge_count} (expected: 9)")
        print(f"[Step 2 - Extrude] Edges {'PASS' if edge_count == 9 else 'MISMATCH'}")
    
        vertex_count = result.vertices().size()
        print(f"[Step 2 - Extrude] Vertex count: {vertex_count} (expected: 6)")
        print(f"[Step 2 - Extrude] Vertices {'PASS' if vertex_count == 6 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Face types ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected: 5 — all faces are planar for a prism)")
        print(f"[Step 2 - Extrude] Planar faces {'PASS' if planar_faces == 5 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Bounding box position ---
        print(f"[Step 2 - Extrude] BBox xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}")
        print(f"[Step 2 - Extrude] BBox ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f}")
        print(f"[Step 2 - Extrude] BBox zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
    
        # --- Debug: Step 2 - Center of mass ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Extrude] Center of mass: ({com.x:.2f}, {com.y:.2f}, {com.z:.2f})")
        # For a right triangle prism: CoM x = 40/3 ≈ 13.33, y = 30/3 = 10.00, z = 10.00
        expected_com_x = 40.0 / 3.0
        expected_com_y = 30.0 / 3.0
        expected_com_z = 10.0
        print(f"[Step 2 - Extrude] Expected CoM: ({expected_com_x:.2f}, {expected_com_y:.2f}, {expected_com_z:.2f})")
        print(f"[Step 2 - Extrude] CoM {'PASS' if abs(com.x - expected_com_x) < 0.1 and abs(com.y - expected_com_y) < 0.1 and abs(com.z - expected_com_z) < 0.1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - 40.0) < TOL, f"BBox X: expected 40.0, got {bb.xlen:.4f}"
        assert abs(bb.ylen - 30.0) < TOL, f"BBox Y: expected 30.0, got {bb.ylen:.4f}"
        assert abs(bb.zlen - 20.0) < TOL, f"BBox Z: expected 20.0, got {bb.zlen:.4f}"
    
        # BBox origin (right angle at origin, extrude upward)
        assert abs(bb.xmin - 0.0) < TOL, f"BBox xmin: expected 0.0, got {bb.xmin:.4f}"
        assert abs(bb.ymin - 0.0) < TOL, f"BBox ymin: expected 0.0, got {bb.ymin:.4f}"
        assert abs(bb.zmin - 0.0) < TOL, f"BBox zmin: expected 0.0, got {bb.zmin:.4f}"
        assert abs(bb.xmax - 40.0) < TOL, f"BBox xmax: expected 40.0, got {bb.xmax:.4f}"
        assert abs(bb.ymax - 30.0) < TOL, f"BBox ymax: expected 30.0, got {bb.ymax:.4f}"
        assert abs(bb.zmax - 20.0) < TOL, f"BBox zmax: expected 20.0, got {bb.zmax:.4f}"
    
        # Volume: (1/2 * base * height) * depth = 0.5 * 40 * 30 * 20 = 12000
        expected_vol = 0.5 * 40.0 * 30.0 * 20.0
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) < 0.1, f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: 5 (2 triangular end caps + 3 rectangular sides)
        assert result.faces().size() == 5, f"Face count: expected 5, got {result.faces().size()}"
    
        # All faces are planar (triangular prism has no curved faces)
        assert result.faces("%Plane").size() == 5, f"Planar faces: expected 5, got {result.faces('%Plane').size()}"
    
        # Edge count: 9 (3 on bottom + 3 on top + 3 vertical)
        assert result.edges().size() == 9, f"Edge count: expected 9, got {result.edges().size()}"
    
        # Vertex count: 6 (3 bottom + 3 top)
        assert result.vertices().size() == 6, f"Vertex count: expected 6, got {result.vertices().size()}"
    
        # Center of mass
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x - 40.0 / 3.0) < 0.1, f"CoM X: expected {40.0/3.0:.4f}, got {com.x:.4f}"
        assert abs(com.y - 30.0 / 3.0) < 0.1, f"CoM Y: expected {30.0/3.0:.4f}, got {com.y:.4f}"
        assert abs(com.z - 10.0) < 0.1, f"CoM Z: expected 10.0, got {com.z:.4f}"
    
        # Verify the right-angle corner point (0,0,0) is a vertex of the solid
        solid = result.val()
        assert solid.isInside((40.0/3.0, 30.0/3.0, 10.0)), "Center of mass should be inside the solid"
        assert not solid.isInside((40.0, 30.0, 10.0)), "Corner (40,30,10) should be outside the solid (hypotenuse side)"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00006136/gpt_generated.stl')
