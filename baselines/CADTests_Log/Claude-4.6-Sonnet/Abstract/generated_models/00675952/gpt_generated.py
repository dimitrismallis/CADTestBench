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
        bottom_base = 60.0   # width of bottom edge
        top_base    = 40.0   # width of top edge
        trap_height = 30.0   # height of trapezoid (in Y)
        depth       = 20.0   # extrusion depth (in Z)
    
        # Trapezoid vertices (centered horizontally):
        # Bottom-left: (-30, 0), Bottom-right: (30, 0)
        # Top-right:   (20, 30), Top-left:    (-20, 30)
        b_half = bottom_base / 2.0   # 30
        t_half = top_base    / 2.0   # 20
    
        # --- Step 1: Draw the trapezoid profile on XY plane ---
        result = (
            cq.Workplane("XY")
            .moveTo(-b_half, 0)           # start at bottom-left
            .lineTo( b_half, 0)           # bottom edge (right)
            .lineTo( t_half, trap_height) # right slanted edge
            .lineTo(-t_half, trap_height) # top edge (left)
            .close()                      # left slanted edge back to start
            .extrude(depth)               # extrude along Z
        )
    
        # --- Debug: Step 1 - Trapezoid sketch + extrude ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Trapezoid Prism] BoundingBox:")
        print(f"  xlen={bb.xlen:.3f} (expected {bottom_base:.1f})")
        print(f"  ylen={bb.ylen:.3f} (expected {trap_height:.1f})")
        print(f"  zlen={bb.zlen:.3f} (expected {depth:.1f})")
        print(f"  xmin={bb.xmin:.3f}, xmax={bb.xmax:.3f}")
        print(f"  ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f}")
        print(f"  zmin={bb.zmin:.3f}, zmax={bb.zmax:.3f}")
    
        trap_area = (bottom_base + top_base) / 2.0 * trap_height
        expected_vol = trap_area * depth
        actual_vol   = result.val().Volume()
        print(f"[Step 1 - Volume] Actual={actual_vol:.3f}, Expected={expected_vol:.3f}")
        print(f"[Step 1 - Volume] {'PASS' if abs(actual_vol - expected_vol) < 0.1 else 'MISMATCH: volume wrong'}")
    
        face_count = result.faces().size()
        print(f"[Step 1 - Faces] Count={face_count} (expected 6 for a trapezoidal prism)")
        print(f"[Step 1 - Faces] {'PASS' if face_count == 6 else 'MISMATCH: face count wrong'}")
    
        edge_count = result.edges().size()
        print(f"[Step 1 - Edges] Count={edge_count} (expected 12 for a trapezoidal prism)")
        print(f"[Step 1 - Edges] {'PASS' if edge_count == 12 else 'MISMATCH: edge count wrong'}")
    
        vertex_count = result.vertices().size()
        print(f"[Step 1 - Vertices] Count={vertex_count} (expected 8 for a trapezoidal prism)")
        print(f"[Step 1 - Vertices] {'PASS' if vertex_count == 8 else 'MISMATCH: vertex count wrong'}")
    
        # Check planar faces (all 6 should be planar for a prism with flat trapezoid)
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 1 - Planar Faces] Count={planar_faces} (expected 6)")
        print(f"[Step 1 - Planar Faces] {'PASS' if planar_faces == 6 else 'MISMATCH: planar face count wrong'}")
    
        # Check no cylindrical faces (no holes)
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 1 - Cylindrical Faces] Count={cyl_faces} (expected 0)")
        print(f"[Step 1 - Cylindrical Faces] {'PASS' if cyl_faces == 0 else 'MISMATCH: unexpected cylindrical faces'}")
    
        # Check top and bottom faces exist
        top_face_z    = result.faces(">Z").val().BoundingBox().zmax
        bottom_face_z = result.faces("<Z").val().BoundingBox().zmin
        print(f"[Step 1 - Top face Z]    zmax={top_face_z:.3f} (expected {depth:.1f})")
        print(f"[Step 1 - Bottom face Z] zmin={bottom_face_z:.3f} (expected 0.0)")
        print(f"[Step 1 - Z faces] {'PASS' if abs(top_face_z - depth) < 0.01 and abs(bottom_face_z) < 0.01 else 'MISMATCH: Z face positions wrong'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - bottom_base) < TOL, \
            f"X extent: expected {bottom_base}, got {bb.xlen}"
        assert abs(bb.ylen - trap_height) < TOL, \
            f"Y extent: expected {trap_height}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, \
            f"Z extent: expected {depth}, got {bb.zlen}"
    
        # Origin alignment checks
        assert abs(bb.xmin - (-b_half)) < TOL, \
            f"xmin: expected {-b_half}, got {bb.xmin}"
        assert abs(bb.xmax - b_half) < TOL, \
            f"xmax: expected {b_half}, got {bb.xmax}"
        assert abs(bb.ymin - 0.0) < TOL, \
            f"ymin: expected 0.0, got {bb.ymin}"
        assert abs(bb.ymax - trap_height) < TOL, \
            f"ymax: expected {trap_height}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, \
            f"zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - depth) < TOL, \
            f"zmax: expected {depth}, got {bb.zmax}"
    
        # Volume check
        trap_area    = (bottom_base + top_base) / 2.0 * trap_height
        expected_vol = trap_area * depth
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) < 0.1, \
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
    
        # Topology checks
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # All faces should be planar (no curves in a trapezoidal prism)
        assert result.faces("%Plane").size() == 6, \
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Top face area = top_base * depth
        top_face_area = result.faces(">Y").val().Area()
        expected_top_area = top_base * depth
        assert abs(top_face_area - expected_top_area) < 0.1, \
            f"Top face area: expected {expected_top_area:.3f}, got {top_face_area:.3f}"
    
        # Bottom face area = bottom_base * depth
        bottom_face_area = result.faces("<Y").val().Area()
        expected_bottom_area = bottom_base * depth
        assert abs(bottom_face_area - expected_bottom_area) < 0.1, \
            f"Bottom face area: expected {expected_bottom_area:.3f}, got {bottom_face_area:.3f}"
    
        # Front and back faces (Z-normal) should each have area = trapezoid area
        front_face_area = result.faces(">Z").val().Area()
        back_face_area  = result.faces("<Z").val().Area()
        assert abs(front_face_area - trap_area) < 0.1, \
            f"Front face area: expected {trap_area:.3f}, got {front_face_area:.3f}"
        assert abs(back_face_area - trap_area) < 0.1, \
            f"Back face area: expected {trap_area:.3f}, got {back_face_area:.3f}"
    
        # Point inside the solid (centroid of trapezoid cross-section, mid-depth)
        cx = 0.0
        cy = trap_height / 3.0 * (bottom_base + 2 * top_base) / (bottom_base + top_base)
        cz = depth / 2.0
        assert result.val().isInside((cx, cy, cz)), \
            f"Centroid point ({cx:.2f}, {cy:.2f}, {cz:.2f}) should be inside the solid"
    
        # Point outside the solid (above the top edge)
        assert not result.val().isInside((0.0, trap_height + 5.0, depth / 2.0)), \
            "Point above trapezoid should be outside the solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00675952/gpt_generated.stl')
