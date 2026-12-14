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
        # --- Parameters (units as given) ---
        rect_w = 0.75   # X size (width)
        rect_h = 0.50   # Y size (height)
        cut_s  = 0.25   # square cutout side
        depth  = 0.25   # extrusion depth (+Z)
    
        # Square placement: centered in X, top edge aligned with rectangle top edge
        rect_top_y = rect_h / 2.0
        cut_center_y = rect_top_y - cut_s / 2.0  # center of square in Y
    
        # --- Step 1: Create the base rectangular prism ---
        result = cq.Workplane("XY").rect(rect_w, rect_h).extrude(depth)
    
        # --- Step 2: Cut the square notch from the top face down through all ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, cut_center_y)
            .rect(cut_s, cut_s)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions should remain those of the base block
        assert abs(bb.xlen - rect_w) < TOL, f"Overall X: expected {rect_w}, got {bb.xlen}"
        assert abs(bb.ylen - rect_h) < TOL, f"Overall Y: expected {rect_h}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Overall Z: expected {depth}, got {bb.zlen}"
    
        # Expected volume: (rect area - square area) * depth
        expected_area = rect_w * rect_h - cut_s * cut_s
        expected_vol = expected_area * depth
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # One solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Should be purely planar (prismatic with rectangular notch)
        all_faces = result.faces().size()
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == all_faces, f"Planar faces: expected all faces planar ({all_faces}), got {plane_faces}"
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Top and bottom faces should be single faces (each is a rectangle with a rectangular notch on top)
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Containment checks
        # Point in the cutout region (center of cutout at mid-depth) must be outside
        cut_pt = (0.0, cut_center_y, depth / 2.0)
        assert not solid.isInside(cut_pt, tolerance=1e-9), (
            f"Cutout containment: expected point {cut_pt} outside solid, but it is inside"
        )
    
        # Point in remaining material should be inside
        keep_pt = (-rect_w/2 + 0.05, -rect_h/2 + 0.05, depth / 2.0)
        assert solid.isInside(keep_pt, tolerance=1e-9), (
            f"Material containment: expected point {keep_pt} inside solid, but it is outside"
        )
    
        # Symmetry: cut is centered in X, so COM.x should be ~0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-9, f"COM X symmetry: expected ~0, got {com.x}"
    
        # Uniform extrusion thickness: COM.z at mid-depth
        assert abs(com.z - depth / 2.0) < 1e-9, f"COM Z: expected {depth/2.0}, got {com.z}"
    
        # COM.y should be shifted slightly downward vs 0 because material removed near the top
        assert com.y < 0.0, f"COM Y shift: expected negative (cutout near +Y), got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00681999/gpt_generated.stl')
