import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given by prompt) ---
        bottom_len = 0.628103
        top_len = 0.240157
        height = 0.722001
        top_shift_right = 0.009237  # relative to bottom center
        thickness = 0.011084
        final_shift_left = 0.018474
    
        # --- Step 1: Create trapezium sketch using explicit corner coordinates ---
        bl = (-bottom_len / 2.0, 0.0)
        br = ( bottom_len / 2.0, 0.0)
        tl = (top_shift_right - top_len / 2.0, height)
        tr = (top_shift_right + top_len / 2.0, height)
    
        profile = (
            cq.Workplane("XY")
            .moveTo(*bl)
            .lineTo(*br)
            .lineTo(*tr)
            .lineTo(*tl)
            .close()
        )
    
        # --- Step 2: Extrude to plate thickness ---
        plate = profile.extrude(thickness)
    
        # --- Step 3: Translate slightly to the left ---
        result = plate.translate((-final_shift_left, 0.0, 0.0))
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.ylen - height) < TOL, f"Overall Y: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bb.zlen}"
    
        xs = [bl[0], br[0], tl[0], tr[0]]
        expected_xlen = max(xs) - min(xs)
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X: expected {expected_xlen}, got {bb.xlen}"
    
        # Face types/count for an extruded quadrilateral: 6 planar faces, no cylindrical faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 6, f"Planar faces: expected 6, got {plane_faces}"
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check: volume = trapezium area * thickness; area = (a+b)/2 * h
        area = (bottom_len + top_len) * 0.5 * height
        expected_vol = area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(1e-9, expected_vol * 1e-3), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Measure bottom and top edge lengths from the bottom planar face (<Z).
        # On that face, the bottom trapezium edge is at min Y and the top trapezium edge is at max Y.
        bottom_face = result.faces("<Z")
        assert bottom_face.size() == 1, f"Bottom face count: expected 1, got {bottom_face.size()}"
    
        bottom_edge = bottom_face.edges("<Y").val()
        top_edge = bottom_face.edges(">Y").val()
    
        bottom_edge_len = bottom_edge.BoundingBox().xlen
        top_edge_len_meas = top_edge.BoundingBox().xlen
    
        assert abs(bottom_edge_len - bottom_len) < 5e-4, (
            f"Bottom edge length: expected {bottom_len}, got {bottom_edge_len}"
        )
        assert abs(top_edge_len_meas - top_len) < 5e-4, (
            f"Top edge length: expected {top_len}, got {top_edge_len_meas}"
        )
    
        # Verify the top edge center shift (after final translation)
        top_edge_center_x = top_edge.CenterOfBoundBox().x
        expected_top_center_x = top_shift_right - final_shift_left
        assert abs(top_edge_center_x - expected_top_center_x) < 5e-4, (
            f"Top edge center X: expected {expected_top_center_x}, got {top_edge_center_x}"
        )
    
        # Verify the bottom edge center is at -final_shift_left
        bottom_edge_center_x = bottom_edge.CenterOfBoundBox().x
        expected_bottom_center_x = -final_shift_left
        assert abs(bottom_edge_center_x - expected_bottom_center_x) < 5e-4, (
            f"Bottom edge center X: expected {expected_bottom_center_x}, got {bottom_edge_center_x}"
        )
    
        # Containment spot-checks
        inside_pt = ((expected_top_center_x + expected_bottom_center_x) * 0.5, height * 0.5, thickness * 0.5)
        outside_pt = (bb.xmax + 0.1, height * 0.5, thickness * 0.5)
        assert solid.isInside(inside_pt, tolerance=1e-9), f"Containment: expected inside at {inside_pt}"
        assert not solid.isInside(outside_pt, tolerance=1e-9), f"Containment: expected outside at {outside_pt}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00999141/gpt_generated.stl')
