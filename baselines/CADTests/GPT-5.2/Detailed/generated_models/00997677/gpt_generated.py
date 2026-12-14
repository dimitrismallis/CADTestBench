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
        base_L = 1.5
        base_W = 0.75
        base_T = 0.034954
    
        col_L = 0.35911
        col_W = 0.581568
        col_H = 0.699153
    
        margin = 0.055864  # margin from the base edge (along length direction, at each end)
    
        # Derived placement: columns centered in Y, and inset from +/-X ends by margin
        x_center_offset = base_L / 2 - margin - col_L / 2
        col_centers = [(-x_center_offset, 0.0), (x_center_offset, 0.0)]
    
        # --- Step 1: Base plate ---
        result = cq.Workplane("XY").rect(base_L, base_W).extrude(base_T)
    
        # --- Step 2: Two rectangular columns protruding from the top face of the base plate ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(col_centers)
            .rect(col_L, col_W)
            .extrude(col_H)
        )
    
        # --- Step 3: Translate so the base of columns aligns with bottom of base rectangle ---
        # Columns start at z=base_T, so shift entire assembly down by base_T so columns start at z=0.
        result = result.translate((0, 0, -base_T))
    
        # --- Final object verification ---
        TOL = 1e-3  # tighter than 0.01 given the small dimensions
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = base_L
        expected_y = base_W
        expected_z = base_T + col_H  # overall height unchanged by translation
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z length: expected {expected_z}, got {bb.zlen}"
    
        # Bounding extents after translation: bottom at -base_T, top at col_H
        assert abs(bb.zmin - (-base_T)) < TOL, f"Z min: expected {-base_T}, got {bb.zmin}"
        assert abs(bb.zmax - (col_H)) < TOL, f"Z max: expected {col_H}, got {bb.zmax}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: base + 2 columns (no overlap beyond sharing a face)
        expected_vol = (base_L * base_W * base_T) + 2 * (col_L * col_W * col_H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Planar faces: base (6) + each column adds 4 sides + 1 top (bottom is merged into base top)
        expected_planar_faces = 6 + 2 * 5
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == expected_planar_faces, f"Planar faces: expected {expected_planar_faces}, got {planar_faces}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Symmetry / centering: overall should be centered at X=0 and Y=0
        c = solid.CenterOfBoundBox()
        assert abs(c.x) < TOL, f"Bounding box center X: expected 0, got {c.x}"
        assert abs(c.y) < TOL, f"Bounding box center Y: expected 0, got {c.y}"
        assert abs(c.z - (bb.zmin + bb.zlen / 2)) < TOL, f"Bounding box center Z mismatch: got {c.z}"
    
        # Feature presence checks via point-inside:
        # Point inside left and right column volumes (mid-height)
        test_z = col_H * 0.5
        inside_left = solid.isInside((col_centers[0][0], 0.0, test_z), tolerance=1e-6)
        inside_right = solid.isInside((col_centers[1][0], 0.0, test_z), tolerance=1e-6)
        assert inside_left, "Containment: expected point inside left column to be inside solid, got outside"
        assert inside_right, "Containment: expected point inside right column to be inside solid, got outside"
    
        # Point between columns above base should be empty (since columns at ends)
        gap_point = solid.isInside((0.0, 0.0, test_z), tolerance=1e-6)
        assert not gap_point, "Containment: expected point between columns (above base) to be outside solid, got inside"
    
        # Point within base thickness below columns should be inside
        base_mid_z = -base_T * 0.5
        assert solid.isInside((0.0, 0.0, base_mid_z), tolerance=1e-6), (
            "Containment: expected point in base plate to be inside solid, got outside"
        )
    
        # Verify margin along X: nearest column outer face should be margin away from base end
        # Base ends at +/- base_L/2. Column extends half col_L from its center.
        expected_margin = margin
        actual_margin = (base_L / 2) - (abs(col_centers[1][0]) + col_L / 2)
        assert abs(actual_margin - expected_margin) < TOL, (
            f"Column end margin: expected {expected_margin}, got {actual_margin}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997677/gpt_generated.stl')
