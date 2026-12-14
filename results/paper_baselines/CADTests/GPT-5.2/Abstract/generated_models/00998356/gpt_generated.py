import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        base_w = 80.0
        height = 60.0
        top_cut_y = 50.0
    
        fillet_r = 6.0
        hole_d = 3.0
        hole_offset = 7.0
        thickness = 10.0
    
        assert 0 < top_cut_y < height
        assert 0 < fillet_r < min(base_w, height) / 3
        assert hole_d > 0 and hole_offset > hole_d
    
        # --- Step 1: Start from an isosceles triangle definition ---
        p_left  = (-base_w / 2.0, 0.0)
        p_right = ( base_w / 2.0, 0.0)
        p_apex  = (0.0, height)
    
        # --- Step 2: Cut off top corner with horizontal line y=top_cut_y (compute intersection points) ---
        # On left side (p_left -> p_apex), param t = y/height
        t = top_cut_y / height
        x_top_left = p_left[0] + t * (p_apex[0] - p_left[0])
        x_top_right = p_right[0] + t * (p_apex[0] - p_right[0])
        p_top_left = (x_top_left, top_cut_y)
        p_top_right = (x_top_right, top_cut_y)
    
        # Profile is a "triangle with flat top" => quadrilateral
        profile_pts = [p_left, p_right, p_top_right, p_top_left]
    
        # --- Step 3: Build 2D sketch of the truncated triangle (quadrilateral) and fillet bottom corners ---
        prof_sk = cq.Sketch().polygon(profile_pts)
        prof_sk = prof_sk.vertices("<Y").fillet(fillet_r)  # only bottom two corners
    
        # --- Step 4: Add small holes near each corner (4 corners) ---
        hole_pts = [
            (p_left[0] + hole_offset,   p_left[1] + hole_offset),        # bottom-left inward
            (p_right[0] - hole_offset,  p_right[1] + hole_offset),       # bottom-right inward
            (p_top_left[0] + hole_offset,  p_top_left[1] - hole_offset), # top-left inward
            (p_top_right[0] - hole_offset, p_top_right[1] - hole_offset) # top-right inward
        ]
        prof_sk = prof_sk.push(hole_pts).circle(hole_d / 2.0, mode="s")
    
        # --- Step 5: Extrude to 3D ---
        result = cq.Workplane("XY").placeSketch(prof_sk).extrude(thickness)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.zlen - thickness) < TOL, f"Z thickness: expected {thickness}, got {bb.zlen}"
        assert abs(bb.xlen - base_w) < 0.25, f"X overall: expected ~{base_w}, got {bb.xlen}"
        assert abs(bb.ymin - 0.0) < 0.25, f"Y min: expected ~0, got {bb.ymin}"
        assert abs(bb.ymax - top_cut_y) < 0.25, f"Y max: expected ~{top_cut_y}, got {bb.ymax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Symmetry about YZ plane
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 0.2, f"Center of mass X: expected ~0, got {com.x}"
    
        # Holes: 4 through holes => 4 cylindrical faces
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 4, f"Cylindrical faces (holes): expected 4, got {cyl_faces}"
    
        # Confirm hole voids at mid thickness
        z_mid = bb.zmin + thickness / 2.0
        for i, (hx, hy) in enumerate(hole_pts):
            inside = solid.isInside((hx, hy, z_mid), tolerance=1e-6)
            assert inside is False, f"Hole {i}: expected void at ({hx:.2f},{hy:.2f},{z_mid:.2f}), got isInside={inside}"
    
        # Volume check (approx): trapezoid area * thickness - holes
        # Trapezoid parallel sides: bottom = base_w, top = (p_top_right.x - p_top_left.x)
        top_w = p_top_right[0] - p_top_left[0]
        trap_area = (base_w + top_w) / 2.0 * top_cut_y
    
        approx_prism_vol = trap_area * thickness
        holes_vol = 4.0 * (math.pi * (hole_d / 2.0) ** 2) * thickness
        expected_vol_approx = approx_prism_vol - holes_vol
    
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol_approx) / expected_vol_approx
        # fillets change area somewhat; allow moderate tolerance
        assert rel_err < 0.12, (
            f"Volume: expected approx {expected_vol_approx:.1f} mm^3, got {actual_vol:.1f} mm^3 "
            f"(rel err {rel_err:.3f})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00998356/gpt_generated.stl')
