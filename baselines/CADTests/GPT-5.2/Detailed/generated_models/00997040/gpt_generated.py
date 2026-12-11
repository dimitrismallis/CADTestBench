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
        # --- Parameters (units as provided) ---
        L = 0.75          # base thin rectangle length (X direction)
        H = 0.0018        # base thin rectangle height (Y direction)
        W = 0.042         # referenced "width" used for proportions
        d = 0.84          # extrusion depth (Z direction), ~20*W
    
        s1 = 0.021        # first square side length
        s2 = 0.0192       # second (slightly smaller) square side length
    
        # --- Step 1: Create a closed 2D profile from three rectangles (as a single face) ---
        base_center = (0.0, H / 2.0)
        sq1_center  = (s1 / 2.0, H + s1 / 2.0)
        sq2_center  = (s1 - s2 / 2.0, H + s1 + s2 / 2.0)
    
        profile = (
            cq.Workplane("XY")
            .pushPoints([base_center]).rect(L, H, centered=True)
            .pushPoints([sq1_center]).rect(s1, s1, centered=True)
            .pushPoints([sq2_center]).rect(s2, s2, centered=True)
            .combine()
        )
    
        # --- Step 2: Extrude the front profile to depth d ---
        result = profile.extrude(d)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        exp_x = L
        exp_y = H + s1 + s2
        exp_z = d
    
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z length: expected {exp_z}, got {bb.zlen}"
    
        # Extrude from z=0 to z=d
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - d) < TOL, f"Z max: expected {d}, got {bb.zmax}"
    
        # Expected extents in X and Y
        assert abs(bb.xmin + L / 2) < TOL, f"X min: expected {-L/2}, got {bb.xmin}"
        assert abs(bb.xmax - L / 2) < TOL, f"X max: expected {L/2}, got {bb.xmax}"
        assert abs(bb.ymin - 0.0) < TOL, f"Y min: expected 0.0, got {bb.ymin}"
        assert abs(bb.ymax - (H + s1 + s2)) < TOL, f"Y max: expected {H+s1+s2}, got {bb.ymax}"
    
        # Volume: stacked (non-overlapping in Y) rectangles => sum of areas * depth
        exp_vol = (L * H + s1 * s1 + s2 * s2) * d
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 1e-6, f"Volume: expected {exp_vol}, got {actual_vol}"
    
        # End caps are faces with normals along ±Z
        n_top = result.faces("+Z").size()
        n_bot = result.faces("-Z").size()
        assert n_top == 1, f"Top end cap faces (+Z): expected 1, got {n_top}"
        assert n_bot == 1, f"Bottom end cap faces (-Z): expected 1, got {n_bot}"
    
        # No curved faces expected
        n_cyl = result.faces("%Cylinder").size()
        assert n_cyl == 0, f"Cylindrical faces: expected 0, got {n_cyl}"
    
        # All faces planar for this prismatic solid
        n_faces_total = result.faces().size()
        n_faces_plane = result.faces("%Plane").size()
        assert n_faces_total == n_faces_plane, (
            f"Planar faces: expected all planar (total {n_faces_total}), got planar {n_faces_plane}"
        )
    
        # Center of mass z should be mid-depth for a uniform extrusion
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.z - d / 2) < TOL, f"COM.z: expected {d/2}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997040/gpt_generated.stl')
