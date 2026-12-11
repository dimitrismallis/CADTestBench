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
        bottom_width = 60.0   # bottom edge of trapezoid
        top_width    = 30.0   # top edge of trapezoid
        trap_height  = 40.0   # 2D height of trapezoid (Y direction)
        extrude_depth = 20.0  # extrusion depth (Z direction)
    
        # Derived: half-widths and Y positions (centered at origin)
        b_half = bottom_width / 2.0   # 30
        t_half = top_width / 2.0      # 15
        y_bot  = -trap_height / 2.0   # -20
        y_top  =  trap_height / 2.0   #  20
    
        # --- Step 1: Draw the isosceles trapezoid profile using lineTo ---
        # Vertices (CCW order):
        #   BL = (-30, -20), BR = (30, -20), TR = (15, 20), TL = (-15, 20)
        result = (
            cq.Workplane("XY")
            .moveTo(-b_half, y_bot)          # Bottom-Left
            .lineTo( b_half, y_bot)          # Bottom-Right
            .lineTo( t_half, y_top)          # Top-Right
            .lineTo(-t_half, y_top)          # Top-Left
            .close()                          # back to Bottom-Left
            .extrude(extrude_depth)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        trap_area = (bottom_width + top_width) / 2.0 * trap_height
        expected_vol = trap_area * extrude_depth
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
    
        print(f"[Step 1 - Trapezoid Prism] BoundingBox:")
        print(f"  xlen={bb.xlen:.3f} (expected {bottom_width:.1f})")
        print(f"  ylen={bb.ylen:.3f} (expected {trap_height:.1f})")
        print(f"  zlen={bb.zlen:.3f} (expected {extrude_depth:.1f})")
        print(f"[Step 1 - Trapezoid Prism] Volume: {vol:.3f} (expected {expected_vol:.3f})")
        print(f"[Step 1 - Trapezoid Prism] Faces: {face_count} (expected 6 for a prism)")
        print(f"[Step 1 - Trapezoid Prism] Edges: {edge_count} (expected 12 for a prism)")
        print(f"[Step 1 - Trapezoid Prism] Vertices: {vertex_count} (expected 8 for a prism)")
    
        bb_x_ok  = abs(bb.xlen - bottom_width) < 0.01
        bb_y_ok  = abs(bb.ylen - trap_height)  < 0.01
        bb_z_ok  = abs(bb.zlen - extrude_depth) < 0.01
        vol_ok   = abs(vol - expected_vol) / expected_vol < 0.01
        face_ok  = face_count == 6
        edge_ok  = edge_count == 12
        vert_ok  = vertex_count == 8
    
        print(f"[Step 1 - Trapezoid Prism] BBox X: {'PASS' if bb_x_ok else 'MISMATCH'}")
        print(f"[Step 1 - Trapezoid Prism] BBox Y: {'PASS' if bb_y_ok else 'MISMATCH'}")
        print(f"[Step 1 - Trapezoid Prism] BBox Z: {'PASS' if bb_z_ok else 'MISMATCH'}")
        print(f"[Step 1 - Trapezoid Prism] Volume: {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 1 - Trapezoid Prism] Faces:  {'PASS' if face_ok else 'MISMATCH'}")
        print(f"[Step 1 - Trapezoid Prism] Edges:  {'PASS' if edge_ok else 'MISMATCH'}")
        print(f"[Step 1 - Trapezoid Prism] Verts:  {'PASS' if vert_ok else 'MISMATCH'}")
    
        # --- Debug: Check symmetry (center of mass should be at x=0, y=0) ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 1 - Symmetry] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 1 - Symmetry] Expected CoM x≈0, y≈0, z≈{extrude_depth/2:.1f}")
        sym_x_ok = abs(com.x) < 0.01
        sym_z_ok = abs(com.z - extrude_depth / 2.0) < 0.01
        print(f"[Step 1 - Symmetry] CoM X: {'PASS' if sym_x_ok else 'MISMATCH'}")
        print(f"[Step 1 - Symmetry] CoM Z: {'PASS' if sym_z_ok else 'MISMATCH'}")
    
        # --- Debug: Check planar vs non-planar faces ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 1 - Faces] Planar faces: {planar_faces} (expected 6 — all faces of a trapezoid prism are planar)")
        print(f"[Step 1 - Faces] {'PASS' if planar_faces == 6 else 'MISMATCH'}")
    
        # --- Debug: Check top and bottom faces ---
        top_face_count = result.faces(">Z").size()
        bot_face_count = result.faces("<Z").size()
        print(f"[Step 1 - Faces] Top face count (>Z): {top_face_count} (expected 1)")
        print(f"[Step 1 - Faces] Bot face count (<Z): {bot_face_count} (expected 1)")
    
        # --- Debug: Check bounding box extents ---
        print(f"[Step 1 - BBox extents] xmin={bb.xmin:.3f}, xmax={bb.xmax:.3f}")
        print(f"[Step 1 - BBox extents] ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f}")
        print(f"[Step 1 - BBox extents] zmin={bb.zmin:.3f}, zmax={bb.zmax:.3f}")
        print(f"[Step 1 - BBox extents] xmin≈-30: {'PASS' if abs(bb.xmin - (-b_half)) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - BBox extents] xmax≈+30: {'PASS' if abs(bb.xmax - b_half) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - BBox extents] ymin≈-20: {'PASS' if abs(bb.ymin - y_bot) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - BBox extents] ymax≈+20: {'PASS' if abs(bb.ymax - y_top) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - BBox extents] zmin≈0:   {'PASS' if abs(bb.zmin) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - BBox extents] zmax≈20:  {'PASS' if abs(bb.zmax - extrude_depth) < 0.01 else 'MISMATCH'}")
    
        # =========================================================================
        # --- Final object verification ---
        # =========================================================================
        TOL = 0.01
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        trap_area = (bottom_width + top_width) / 2.0 * trap_height
        expected_vol = trap_area * extrude_depth
    
        # Bounding box dimensions
        assert abs(bb.xlen - bottom_width) < TOL, \
            f"BBox X: expected {bottom_width}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - trap_height) < TOL, \
            f"BBox Y: expected {trap_height}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - extrude_depth) < TOL, \
            f"BBox Z: expected {extrude_depth}, got {bb.zlen:.4f}"
    
        # Bounding box extents (centered in X and Y, starts at Z=0)
        assert abs(bb.xmin - (-b_half)) < TOL, \
            f"BBox xmin: expected {-b_half}, got {bb.xmin:.4f}"
        assert abs(bb.xmax - b_half) < TOL, \
            f"BBox xmax: expected {b_half}, got {bb.xmax:.4f}"
        assert abs(bb.ymin - y_bot) < TOL, \
            f"BBox ymin: expected {y_bot}, got {bb.ymin:.4f}"
        assert abs(bb.ymax - y_top) < TOL, \
            f"BBox ymax: expected {y_top}, got {bb.ymax:.4f}"
        assert abs(bb.zmin) < TOL, \
            f"BBox zmin: expected 0, got {bb.zmin:.4f}"
        assert abs(bb.zmax - extrude_depth) < TOL, \
            f"BBox zmax: expected {extrude_depth}, got {bb.zmax:.4f}"
    
        # Volume
        assert abs(vol - expected_vol) / expected_vol < 0.001, \
            f"Volume: expected {expected_vol:.2f}, got {vol:.2f}"
    
        # Topology: a trapezoid prism has 6 faces, 12 edges, 8 vertices
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # All faces are planar (no curved surfaces)
        assert result.faces("%Plane").size() == 6, \
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # Symmetry: center of mass should be at x=0 (isosceles = symmetric about YZ plane)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"CoM X symmetry: expected 0, got {com.x:.4f}"
        assert abs(com.z - extrude_depth / 2.0) < TOL, \
            f"CoM Z: expected {extrude_depth/2:.2f}, got {com.z:.4f}"
    
        # Top face (>Z) and bottom face (<Z) each exist as single faces
        assert result.faces(">Z").size() == 1, \
            f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, \
            f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # The top face should be smaller than the bottom face (trapezoid property)
        top_area = result.faces(">Z").val().Area()
        bot_area = result.faces("<Z").val().Area()
        print(f"[Final] Top face area: {top_area:.3f} (expected {top_width * extrude_depth:.1f}? No — these are XY faces)")
        # Actually top/bottom faces are the trapezoid cross-sections
        # Top face (>Z) = trapezoid at z=20, area = trap_area = 1800
        # But wait: >Z selects the face at maximum Z, which is the top trapezoid face
        # The "top" in Z is the extruded top face (the trapezoid at z=extrude_depth)
        # Both top and bottom trapezoid faces have the same area = trap_area
        assert abs(top_area - trap_area) / trap_area < 0.001, \
            f"Top face area: expected {trap_area:.2f}, got {top_area:.2f}"
        assert abs(bot_area - trap_area) / trap_area < 0.001, \
            f"Bottom face area: expected {trap_area:.2f}, got {bot_area:.2f}"
    
        # Verify a point inside the solid is actually inside
        # Center of the trapezoid at mid-height of extrusion
        # CoM of trapezoid: y_com = h/3 * (b + 2a)/(b + a) where b=bottom, a=top
        # y_com = (40/3) * (60 + 2*30)/(60+30) = (40/3) * 120/90 = (40/3)*(4/3) = 160/9 ≈ -2.22 from center
        # Actually for isosceles trapezoid centered at y=0:
        # centroid_y = (trap_height/3) * (bottom_width + 2*top_width) / (bottom_width + top_width) + y_bot
        centroid_y = y_bot + (trap_height / 3.0) * (bottom_width + 2.0 * top_width) / (bottom_width + top_width)
        inside_point = cq.Vector(0, centroid_y, extrude_depth / 2.0)
        is_inside = result.val().isInside(inside_point)
        assert is_inside, \
            f"Point {(0, centroid_y, extrude_depth/2)} should be inside the solid"
    
        # Verify a point outside the solid is actually outside
        outside_point = cq.Vector(b_half + 5, 0, extrude_depth / 2.0)
        is_outside = not result.val().isInside(outside_point)
        assert is_outside, \
            f"Point {(b_half+5, 0, extrude_depth/2)} should be outside the solid"
    
        print("\n[Final verification] ALL ASSERTIONS PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00985494/gpt_generated.stl')
