import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        # L-shape dimensions
        total_width  = 60.0   # total width of the L (horizontal extent)
        total_height = 80.0   # total height of the L (vertical extent)
        thickness    = 20.0   # thickness of each leg of the L
        extrude_depth = 10.0  # extrusion depth along Z
    
        # --- Step 1: Draw the L-shape 2D profile ---
        # Starting at bottom-left corner (0, 0), going counter-clockwise:
        #   (0,0) -> (total_width, 0)           bottom edge (full width)
        #   -> (total_width, thickness)          right side up to leg thickness
        #   -> (thickness, thickness)            inner horizontal step
        #   -> (thickness, total_height)         inner vertical up
        #   -> (0, total_height)                 top of vertical leg
        #   -> (0, 0)                            back to start (close)
    
        l_shape = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(total_width, 0)
            .lineTo(total_width, thickness)
            .lineTo(thickness, thickness)
            .lineTo(thickness, total_height)
            .lineTo(0, total_height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = l_shape.val()
        print(f"[Step 1 - L-shape profile] Wire type: {type(wire).__name__}")
        # Check bounding box of the wire
        bb = wire.BoundingBox()
        print(f"[Step 1 - L-shape profile] BoundingBox: x=[{bb.xmin:.2f}, {bb.xmax:.2f}], y=[{bb.ymin:.2f}, {bb.ymax:.2f}]")
        print(f"[Step 1 - L-shape profile] xlen={bb.xlen:.2f} (expected {total_width:.2f}), ylen={bb.ylen:.2f} (expected {total_height:.2f})")
        print(f"[Step 1 - L-shape profile] {'PASS' if abs(bb.xlen - total_width) < 0.01 and abs(bb.ylen - total_height) < 0.01 else 'MISMATCH: profile dimensions wrong'}")
    
        # --- Step 2: Extrude the L-shape profile ---
        result = l_shape.extrude(extrude_depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={total_width:.2f}, y={total_height:.2f}, z={extrude_depth:.2f}")
    
        # Volume of L-shape = (total_width * thickness + (total_height - thickness) * thickness) * extrude_depth
        # = (60*20 + 60*20) * 10 = (1200 + 1200) * 10 = 24000
        l_area = total_width * thickness + (total_height - thickness) * thickness
        expected_vol = l_area * extrude_depth
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.2f} (expected {expected_vol:.2f})")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(actual_vol - expected_vol) < 0.1 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected 8 for L-shape extrusion)")
        print(f"[Step 2 - Extrude] Face count {'PASS' if face_count == 8 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Face details ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected 8 — all faces of L extrusion are planar)")
    
        # Check bounding box extents
        print(f"[Step 2 - Extrude] BBox xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}")
        print(f"[Step 2 - Extrude] BBox ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f}")
        print(f"[Step 2 - Extrude] BBox zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
        print(f"[Step 2 - Extrude] BBox dims {'PASS' if abs(bb.xlen - total_width) < 0.01 and abs(bb.ylen - total_height) < 0.01 and abs(bb.zlen - extrude_depth) < 0.01 else 'MISMATCH: bounding box wrong'}")
    
        # --- Debug: Step 2 - Edge counts ---
        edge_count = result.edges().size()
        print(f"[Step 2 - Extrude] Edge count: {edge_count} (expected 18 for L-shape extrusion)")
    
        # --- Debug: Step 2 - Vertex counts ---
        vertex_count = result.vertices().size()
        print(f"[Step 2 - Extrude] Vertex count: {vertex_count} (expected 12 for L-shape extrusion)")
    
        # --- Debug: Step 2 - Center of mass ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Extrude] Center of mass: ({com.x:.3f}, {com.y:.3f}, {com.z:.3f})")
        # Expected CoM z = extrude_depth / 2 = 5.0
        print(f"[Step 2 - Extrude] CoM z {'PASS' if abs(com.z - extrude_depth / 2) < 0.01 else 'MISMATCH: CoM z wrong'}")
    
        # --- Debug: Step 2 - Containment checks ---
        solid = result.val()
        # Point inside the vertical leg (left side)
        p_vert = (thickness / 2, total_height / 2, extrude_depth / 2)
        # Point inside the horizontal base
        p_horiz = (total_width / 2 + thickness / 2, thickness / 2, extrude_depth / 2)
        # Point in the cutout (should be outside)
        p_cutout = (total_width / 2 + thickness / 2, total_height / 2 + thickness / 2, extrude_depth / 2)
    
        print(f"[Step 2 - Extrude] Point in vertical leg {p_vert}: inside={solid.isInside(p_vert)} (expected True)")
        print(f"[Step 2 - Extrude] Point in horizontal base {p_horiz}: inside={solid.isInside(p_horiz)} (expected True)")
        print(f"[Step 2 - Extrude] Point in cutout {p_cutout}: inside={solid.isInside(p_cutout)} (expected False)")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box
        assert abs(bb.xlen - total_width) < TOL, \
            f"X extent: expected {total_width}, got {bb.xlen}"
        assert abs(bb.ylen - total_height) < TOL, \
            f"Y extent: expected {total_height}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_depth) < TOL, \
            f"Z extent: expected {extrude_depth}, got {bb.zlen}"
    
        # Volume
        l_area = total_width * thickness + (total_height - thickness) * thickness
        expected_vol = l_area * extrude_depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) < 0.1, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count (L-extrusion has 8 planar faces: 2 L-faces + 6 side rectangles)
        assert result.faces().size() == 8, \
            f"Face count: expected 8, got {result.faces().size()}"
    
        # All faces are planar
        assert result.faces("%Plane").size() == 8, \
            f"Planar face count: expected 8, got {result.faces('%Plane').size()}"
    
        # Edge count: L-shape has 6 edges per face × 2 faces + 6 connecting edges = 18
        assert result.edges().size() == 18, \
            f"Edge count: expected 18, got {result.edges().size()}"
    
        # Vertex count: 6 vertices per face × 2 = 12
        assert result.vertices().size() == 12, \
            f"Vertex count: expected 12, got {result.vertices().size()}"
    
        # Containment: point inside vertical leg
        assert solid.isInside(p_vert), \
            f"Point {p_vert} should be inside the vertical leg"
    
        # Containment: point inside horizontal base
        assert solid.isInside(p_horiz), \
            f"Point {p_horiz} should be inside the horizontal base"
    
        # Containment: point in cutout region should be outside
        assert not solid.isInside(p_cutout), \
            f"Point {p_cutout} should be outside (in the cutout region)"
    
        # Center of mass Z should be at half the extrusion depth
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.z - extrude_depth / 2) < TOL, \
            f"CoM Z: expected {extrude_depth / 2}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520150/gpt_generated.stl')
