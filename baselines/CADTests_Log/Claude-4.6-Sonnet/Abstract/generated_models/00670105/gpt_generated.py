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
        width = 60.0        # total width of pentagon
        rect_height = 40.0  # height of rectangular lower part
        apex_height = 70.0  # total height (rect + triangular top)
        depth = 40.0        # extrusion depth
    
        # Pentagon vertices (flat bottom, house-shaped):
        # (-30, 0), (30, 0), (30, 40), (0, 70), (-30, 40)
        half_w = width / 2  # 30
    
        # --- Step 1: Create the 2D pentagon profile ---
        # Using Workplane XY, draw the closed pentagon wire
        result = (
            cq.Workplane("XY")
            .moveTo(-half_w, 0)
            .lineTo(half_w, 0)
            .lineTo(half_w, rect_height)
            .lineTo(0, apex_height)
            .lineTo(-half_w, rect_height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wires = result.wires().size()
        print(f"[Step 1 - Pentagon profile] Wire count: {wires} (expected: 1)")
        print(f"[Step 1 - Pentagon profile] {'PASS' if wires == 1 else 'MISMATCH: wire count wrong'}")
    
        # --- Step 2: Extrude the pentagon to create a pentagonal prism ---
        result = result.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Pentagonal prism] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Pentagonal prism] Expected: x={width:.2f}, y={apex_height:.2f}, z={depth:.2f}")
        print(f"[Step 2 - Pentagonal prism] xlen match: {'PASS' if abs(bb.xlen - width) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Pentagonal prism] ylen match: {'PASS' if abs(bb.ylen - apex_height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Pentagonal prism] zlen match: {'PASS' if abs(bb.zlen - depth) < 0.01 else 'MISMATCH'}")
    
        # Volume: area of pentagon cross-section * depth
        # Pentagon area = rect area + triangle area
        rect_area = width * rect_height                          # 60 * 40 = 2400
        tri_area = 0.5 * width * (apex_height - rect_height)    # 0.5 * 60 * 30 = 900
        penta_area = rect_area + tri_area                        # 3300
        expected_vol = penta_area * depth                        # 3300 * 40 = 132000
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Pentagonal prism] Volume: {actual_vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 2 - Pentagonal prism] Volume match: {'PASS' if abs(actual_vol - expected_vol) < 1.0 else 'MISMATCH'}")
    
        # Face count: 5 sides + 2 end caps = 7 faces
        face_count = result.faces().size()
        print(f"[Step 2 - Pentagonal prism] Face count: {face_count} (expected: 7)")
        print(f"[Step 2 - Pentagonal prism] Face count match: {'PASS' if face_count == 7 else 'MISMATCH'}")
    
        # Edge count: 5 edges per end cap * 2 + 5 lateral edges = 15
        edge_count = result.edges().size()
        print(f"[Step 2 - Pentagonal prism] Edge count: {edge_count} (expected: 15)")
        print(f"[Step 2 - Pentagonal prism] Edge count match: {'PASS' if edge_count == 15 else 'MISMATCH'}")
    
        # Vertex count: 5 per end cap * 2 = 10
        vertex_count = result.vertices().size()
        print(f"[Step 2 - Pentagonal prism] Vertex count: {vertex_count} (expected: 10)")
        print(f"[Step 2 - Pentagonal prism] Vertex count match: {'PASS' if vertex_count == 10 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - width) < TOL, \
            f"X dimension: expected {width}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - apex_height) < TOL, \
            f"Y dimension: expected {apex_height}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - depth) < TOL, \
            f"Z dimension (depth): expected {depth}, got {bb.zlen:.4f}"
    
        # Bounding box extents
        assert abs(bb.xmin - (-half_w)) < TOL, \
            f"xmin: expected {-half_w}, got {bb.xmin:.4f}"
        assert abs(bb.xmax - half_w) < TOL, \
            f"xmax: expected {half_w}, got {bb.xmax:.4f}"
        assert abs(bb.ymin - 0.0) < TOL, \
            f"ymin: expected 0.0, got {bb.ymin:.4f}"
        assert abs(bb.ymax - apex_height) < TOL, \
            f"ymax: expected {apex_height}, got {bb.ymax:.4f}"
    
        # Volume check
        assert abs(actual_vol - expected_vol) < 1.0, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Topology checks
        assert result.faces().size() == 7, \
            f"Face count: expected 7, got {result.faces().size()}"
        assert result.edges().size() == 15, \
            f"Edge count: expected 15, got {result.edges().size()}"
        assert result.vertices().size() == 10, \
            f"Vertex count: expected 10, got {result.vertices().size()}"
    
        # All faces should be planar (no curved surfaces)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 7, \
            f"Planar face count: expected 7, got {planar_faces}"
    
        # No cylindrical faces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, \
            f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Check the two end-cap faces (at z=0 and z=depth)
        bottom_faces = result.faces("<Z").size()
        top_faces = result.faces(">Z").size()
        assert bottom_faces == 1, \
            f"Bottom face count: expected 1, got {bottom_faces}"
        assert top_faces == 1, \
            f"Top face count: expected 1, got {top_faces}"
    
        # Check that a point inside the rectangular lower part is inside the solid
        solid = result.val()
        inside_rect = solid.isInside((0, 20, depth / 2))
        assert inside_rect, "Point (0, 20, 20) should be inside the rectangular lower part"
    
        # Check that a point inside the triangular upper part is inside the solid
        inside_tri = solid.isInside((0, 55, depth / 2))
        assert inside_tri, "Point (0, 55, 20) should be inside the triangular upper part"
    
        # Check that a point outside (above apex) is NOT inside the solid
        outside_above = solid.isInside((0, apex_height + 5, depth / 2))
        assert not outside_above, "Point above apex should be outside the solid"
    
        # Check that a point outside (to the side of the triangle) is NOT inside
        # At y=60 (above rect_height=40), x=25 should be outside the slanted face
        outside_side = solid.isInside((25, 60, depth / 2))
        assert not outside_side, "Point (25, 60, 20) should be outside the triangular region"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670105/gpt_generated.stl')
