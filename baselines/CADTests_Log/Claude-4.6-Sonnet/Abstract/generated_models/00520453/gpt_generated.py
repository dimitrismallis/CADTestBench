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
        base_width = 20.0    # base of the isosceles triangle
        height = 80.0        # height (long dimension)
        extrude_depth = 10.0 # extrusion depth
    
        # Triangle vertices:
        # Bottom-left: (-base_width/2, 0)
        # Bottom-right: (base_width/2, 0)
        # Apex: (0, height)
    
        half_base = base_width / 2.0
    
        # --- Step 1: Create the 2D isosceles triangle profile ---
        triangle = (
            cq.Workplane("XY")
            .moveTo(-half_base, 0)
            .lineTo(half_base, 0)
            .lineTo(0, height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_count = triangle.wires().size()
        edge_count = triangle.edges().size()
        print(f"[Step 1 - Triangle Profile] Wire count: {wire_count} (expected: 1)")
        print(f"[Step 1 - Triangle Profile] Edge count: {edge_count} (expected: 3 for a triangle)")
        print(f"[Step 1 - Triangle Profile] {'PASS' if wire_count == 1 and edge_count == 3 else 'MISMATCH: wire or edge count wrong'}")
    
        # --- Step 2: Extrude the triangle profile ---
        result = triangle.extrude(extrude_depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={base_width:.2f}, y={height:.2f}, z={extrude_depth:.2f}")
        vol = result.val().Volume()
        expected_vol = 0.5 * base_width * height * extrude_depth
        print(f"[Step 2 - Extrude] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 5 for triangular prism)")
        print(f"[Step 2 - Extrude] BBox PASS: {abs(bb.xlen - base_width) < 0.01 and abs(bb.ylen - height) < 0.01 and abs(bb.zlen - extrude_depth) < 0.01}")
        print(f"[Step 2 - Extrude] Volume PASS: {abs(vol - expected_vol) / expected_vol < 0.01}")
        print(f"[Step 2 - Extrude] Faces PASS: {face_count == 5}")
    
        # --- Debug: Step 2 - Additional geometry checks ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected: 5 — all faces of a prism are planar)")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces} (expected: 0)")
    
        # Check bounding box position
        print(f"[Step 2 - Extrude] BBox xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f} (expected: -10, 10)")
        print(f"[Step 2 - Extrude] BBox ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f} (expected: 0, 80)")
        print(f"[Step 2 - Extrude] BBox zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f} (expected: 0, 10)")
    
        # Check center of mass
        com = cq.Shape.centerOfMass(result.val())
        # For a triangle: centroid x=0, y=height/3, z=extrude_depth/2
        expected_com_x = 0.0
        expected_com_y = height / 3.0
        expected_com_z = extrude_depth / 2.0
        print(f"[Step 2 - Extrude] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 2 - Extrude] Expected CoM: ({expected_com_x:.4f}, {expected_com_y:.4f}, {expected_com_z:.4f})")
        com_pass = (abs(com.x - expected_com_x) < 0.1 and
                    abs(com.y - expected_com_y) < 0.1 and
                    abs(com.z - expected_com_z) < 0.1)
        print(f"[Step 2 - Extrude] CoM PASS: {com_pass}")
    
        # --- Final object verification ---
        TOL = 0.01
        VOL_TOL_REL = 0.01  # 1% relative tolerance
    
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - base_width) < TOL, \
            f"BBox X: expected {base_width}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - height) < TOL, \
            f"BBox Y: expected {height}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - extrude_depth) < TOL, \
            f"BBox Z: expected {extrude_depth}, got {bb.zlen:.4f}"
    
        # Bounding box position
        assert abs(bb.xmin - (-half_base)) < TOL, \
            f"BBox xmin: expected {-half_base}, got {bb.xmin:.4f}"
        assert abs(bb.xmax - half_base) < TOL, \
            f"BBox xmax: expected {half_base}, got {bb.xmax:.4f}"
        assert abs(bb.ymin - 0.0) < TOL, \
            f"BBox ymin: expected 0.0, got {bb.ymin:.4f}"
        assert abs(bb.ymax - height) < TOL, \
            f"BBox ymax: expected {height}, got {bb.ymax:.4f}"
        assert abs(bb.zmin - 0.0) < TOL, \
            f"BBox zmin: expected 0.0, got {bb.zmin:.4f}"
        assert abs(bb.zmax - extrude_depth) < TOL, \
            f"BBox zmax: expected {extrude_depth}, got {bb.zmax:.4f}"
    
        # Volume check: triangle area * depth = 0.5 * base * height * depth
        vol = result.val().Volume()
        expected_vol = 0.5 * base_width * height * extrude_depth
        assert abs(vol - expected_vol) / expected_vol < VOL_TOL_REL, \
            f"Volume: expected {expected_vol:.4f}, got {vol:.4f}"
    
        # Face count: triangular prism has 5 faces (2 triangular + 3 rectangular)
        face_count = result.faces().size()
        assert face_count == 5, \
            f"Face count: expected 5, got {face_count}"
    
        # All faces should be planar (no curved surfaces)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 5, \
            f"Planar face count: expected 5, got {planar_faces}"
    
        # No cylindrical faces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, \
            f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Edge count: triangular prism has 9 edges
        edge_count = result.edges().size()
        assert edge_count == 9, \
            f"Edge count: expected 9, got {edge_count}"
    
        # Vertex count: triangular prism has 6 vertices
        vertex_count = result.vertices().size()
        assert vertex_count == 6, \
            f"Vertex count: expected 6, got {vertex_count}"
    
        # Center of mass check
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x - 0.0) < 0.1, \
            f"CoM X: expected 0.0, got {com.x:.4f}"
        assert abs(com.y - height / 3.0) < 0.1, \
            f"CoM Y: expected {height/3.0:.4f}, got {com.y:.4f}"
        assert abs(com.z - extrude_depth / 2.0) < 0.1, \
            f"CoM Z: expected {extrude_depth/2.0:.4f}, got {com.z:.4f}"
    
        # Height-to-base ratio check (long triangle: height >> base)
        ratio = height / base_width
        assert ratio >= 3.0, \
            f"Height-to-base ratio: expected >= 3.0 (long triangle), got {ratio:.2f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520453/gpt_generated.stl')
