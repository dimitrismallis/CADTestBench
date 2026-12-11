import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        outer_w = 60.0   # overall X size
        outer_h = 40.0   # overall Y size
        thickness = 10.0 # extrusion thickness in +Z
    
        leg_x = 20.0     # left vertical leg thickness (in X)
        leg_y = 15.0     # bottom horizontal leg thickness (in Y)
    
        # Derived cutout (top-right removed rectangle)
        cut_w = outer_w - leg_x
        cut_h = outer_h - leg_y
        if cut_w <= 0 or cut_h <= 0:
            raise ValueError("Invalid parameters: leg_x/leg_y must be smaller than outer_w/outer_h.")
    
        # Cutout rectangle center, relative to origin at outer rectangle center.
        # For a centered outer rectangle, the top-right corner region has center at:
        cut_cx = (outer_w - leg_x) / 2.0
        cut_cy = (outer_h - leg_y) / 2.0
    
        # --- Step 1: Extrude outer rectangular prism (from Z=0 to Z=thickness) ---
        outer_solid = cq.Workplane("XY").rect(outer_w, outer_h).extrude(thickness)
    
        # --- Step 2: Create and cut the top-right corner prism to form the L ---
        cut_prism = cq.Workplane("XY").center(cut_cx, cut_cy).rect(cut_w, cut_h).extrude(thickness)
        result = outer_solid.cut(cut_prism)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should match the outer dimensions
        assert abs(bb.xlen - outer_w) < TOL, f"Overall X: expected {outer_w}, got {bb.xlen}"
        assert abs(bb.ylen - outer_h) < TOL, f"Overall Y: expected {outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bb.zlen}"
    
        # X/Y should be centered about origin
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
    
        # Z should start at 0 and extend to +thickness for a default extrude from the XY plane
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"Z max: expected {thickness}, got {bb.zmax}"
        assert abs((bb.zmin + bb.zmax) / 2.0 - thickness / 2.0) < TOL, (
            f"Z center: expected {thickness/2.0}, got {(bb.zmin + bb.zmax)/2.0}"
        )
    
        # Volume: outer minus cutout
        expected_vol = (outer_w * outer_h - cut_w * cut_h) * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # L-prism topology expectations:
        # Faces should all be planar; typical L-prism has 8 faces (top, bottom, plus 6 sides)
        all_faces = result.faces().size()
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == all_faces, f"Face types: expected all planar; planar={plane_faces}, total={all_faces}"
        assert all_faces == 8, f"Face count: expected 8 faces for L-prism, got {all_faces}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Containment checks in the mid-plane (z = thickness/2)
        x_min, x_max = -outer_w / 2.0, outer_w / 2.0
        y_min, y_max = -outer_h / 2.0, outer_h / 2.0
        z_mid = thickness / 2.0
    
        removed_x0 = x_min + leg_x
        removed_y0 = y_min + leg_y
    
        # Inside removed corner -> should be outside
        p_removed = ((removed_x0 + x_max) / 2.0, (removed_y0 + y_max) / 2.0, z_mid)
        assert not solid.isInside(p_removed, tolerance=1e-6), (
            f"Removed corner containment: expected outside at {p_removed}"
        )
    
        # Inside left leg -> should be inside
        p_left_leg = (x_min + leg_x / 2.0, y_max - 2.0, z_mid)
        assert solid.isInside(p_left_leg, tolerance=1e-6), f"Left leg containment: expected inside at {p_left_leg}"
    
        # Inside bottom leg -> should be inside
        p_bottom_leg = (x_max - 2.0, y_min + leg_y / 2.0, z_mid)
        assert solid.isInside(p_bottom_leg, tolerance=1e-6), f"Bottom leg containment: expected inside at {p_bottom_leg}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520150/gpt_generated.stl')
