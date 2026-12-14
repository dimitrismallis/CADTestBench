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
        L = 0.982759   # overall length (X)
        W = 0.124138   # overall width (Y)
        cutL = 0.444828  # cut length from each bottom corner (X)
        H = 0.827586   # extrusion height (Z)
        z_shift = 0.077586  # final Z adjustment
    
        midL = L - 2 * cutL
        if midL <= 0:
            raise ValueError(f"Invalid parameters: L - 2*cutL must be > 0, got {midL}")
    
        # --- Step 1: Start from the described base rectangle (conceptually 0..L by 0..W) ---
        # --- Step 2: Apply the two corner cutouts (which span full width W), leaving only the middle web ---
        # The resulting 2D profile is simply a rectangle of size (midL x W) located at x=[cutL, L-cutL], y=[0, W].
        prof = (
            cq.Workplane("XY")
            .moveTo(cutL, 0)
            .rect(midL, W, centered=False)
        )
    
        # --- Step 3: Extrude the sketch ---
        result = prof.extrude(H)
    
        # --- Step 4: Translate to center with respect to width (Y) and adjust height (Z) ---
        result = result.translate((0, -W / 2.0, z_shift))
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions of the resulting solid
        assert abs(bb.xlen - midL) < TOL, f"Overall X length: expected {midL}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Expected extents after operations:
        # X should be [cutL, L-cutL] (unchanged by translation)
        assert abs(bb.xmin - cutL) < TOL, f"X min: expected {cutL}, got {bb.xmin}"
        assert abs(bb.xmax - (L - cutL)) < TOL, f"X max: expected {L - cutL}, got {bb.xmax}"
    
        # Y should be centered about 0 after translation: originally [0,W] -> [-W/2, +W/2]
        assert abs(bb.ymin - (-W / 2.0)) < TOL, f"Y min: expected {-W/2.0}, got {bb.ymin}"
        assert abs(bb.ymax - ( W / 2.0)) < TOL, f"Y max: expected { W/2.0}, got {bb.ymax}"
    
        # Z bottom at z_shift; top at z_shift+H
        assert abs(bb.zmin - z_shift) < TOL, f"Z min: expected {z_shift}, got {bb.zmin}"
        assert abs(bb.zmax - (z_shift + H)) < TOL, f"Z max: expected {z_shift + H}, got {bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check
        expected_vol = (midL * W) * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(TOL, expected_vol * 1e-3), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology: rectangular prism => 6 planar faces, no cylinders
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Containment checks in/out
        z_test = z_shift + H / 2.0
        y_test = 0.0
    
        # removed left region x < cutL
        assert not solid.isInside((cutL / 2.0, y_test, z_test), tolerance=1e-7), (
            "Containment: expected point in left removed region to be outside, but it is inside"
        )
        # removed right region x > L-cutL
        assert not solid.isInside((L - cutL / 2.0, y_test, z_test), tolerance=1e-7), (
            "Containment: expected point in right removed region to be outside, but it is inside"
        )
        # remaining middle
        assert solid.isInside((L / 2.0, y_test, z_test), tolerance=1e-7), (
            "Containment: expected point in middle region to be inside, but it is outside"
        )
    
        # Center of mass checks: centered in Y, and centered in Z at z_shift + H/2
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y - 0.0) < TOL, f"Center of mass Y: expected 0, got {com.y}"
        assert abs(com.z - (z_shift + H / 2.0)) < TOL, f"Center of mass Z: expected {z_shift + H/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00984234/gpt_generated.stl')
