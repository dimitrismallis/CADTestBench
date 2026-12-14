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
        # --- Parameters (mm) ---
        stem_len_y = 120.0          # long vertical rectangle length (along Y)
        width_x = 20.0              # common width of both rectangles (along X)
        thickness_z = 6.0           # extrusion amount for both features (along Z)
    
        cap_len_x = stem_len_y / 4.0  # horizontal bar length ~1/4 of stem length
        cap_pos_y = stem_len_y * 0.30 # connect closer to top (positive Y side)
        cap_skew_x = 8.0              # skew the cap sideways but keep overlap/connection
    
        # --- Step 1: Stem (tall rectangular prism) ---
        result = cq.Workplane("XY").rect(width_x, stem_len_y).extrude(thickness_z)
    
        # --- Step 2: Cap (shorter horizontal rectangle) ---
        # Same width as stem (X), shorter length along X? Actually "horizontal rectangle" means
        # its long side is horizontal; we model it long in X and same width in Y as stem's width.
        # Place it near the top of the stem and skew in X, ensuring it still overlaps the stem.
        cap = (
            cq.Workplane("XY")
            .center(cap_skew_x, cap_pos_y)
            .rect(cap_len_x, width_x)
            .extrude(thickness_z)
        )
    
        # --- Step 3: Union to form T shape ---
        result = result.union(cap)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall extents:
        # X: union of stem [-width/2, +width/2] and cap [skew - cap_len/2, skew + cap_len/2]
        exp_xmin = min(-width_x / 2.0, cap_skew_x - cap_len_x / 2.0)
        exp_xmax = max(+width_x / 2.0, cap_skew_x + cap_len_x / 2.0)
        exp_xlen = exp_xmax - exp_xmin
    
        # Y: union of stem [-stem/2, +stem/2] and cap [cap_pos - width/2, cap_pos + width/2]
        exp_ymin = min(-stem_len_y / 2.0, cap_pos_y - width_x / 2.0)
        exp_ymax = max(+stem_len_y / 2.0, cap_pos_y + width_x / 2.0)
        exp_ylen = exp_ymax - exp_ymin
    
        # Z: both extruded same thickness from XY -> [0, thickness]
        exp_zlen = thickness_z
    
        assert abs(bb.xlen - exp_xlen) < TOL, f"Overall X length: expected {exp_xlen:.3f}, got {bb.xlen:.3f}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"Overall Y length: expected {exp_ylen:.3f}, got {bb.ylen:.3f}"
        assert abs(bb.zlen - exp_zlen) < TOL, f"Overall Z thickness: expected {exp_zlen:.3f}, got {bb.zlen:.3f}"
    
        # Ensure it's a single fused solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Volume check (union of two prisms minus overlap region)
        stem_vol = width_x * stem_len_y * thickness_z
        cap_vol = cap_len_x * width_x * thickness_z
    
        # Overlap area in XY: intersection of rectangles
        # Stem in XY: x in [-w/2, +w/2], y in [-L/2, +L/2]
        # Cap in XY:  x in [skew-capL/2, skew+capL/2], y in [capPos-w/2, capPos+w/2]
        overlap_x = max(0.0, min(width_x / 2.0, cap_skew_x + cap_len_x / 2.0) - max(-width_x / 2.0, cap_skew_x - cap_len_x / 2.0))
        overlap_y = max(0.0, min(stem_len_y / 2.0, cap_pos_y + width_x / 2.0) - max(-stem_len_y / 2.0, cap_pos_y - width_x / 2.0))
        overlap_vol = overlap_x * overlap_y * thickness_z
    
        exp_vol = stem_vol + cap_vol - overlap_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 0.01, f"Volume: expected {exp_vol:.3f}, got {actual_vol:.3f}"
    
        # This model is made only of planar faces (no fillets/holes)
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Face types: expected all planar; planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        # T-shaped union should have 10 planar faces (2 (top/bottom) + 8 side faces) for this orthogonal prism union
        # (This is deterministic for a simple union with a rectangular protrusion.)
        exp_face_count = 10
        actual_face_count = result.faces().size()
        assert actual_face_count == exp_face_count, f"Face count: expected {exp_face_count}, got {actual_face_count}"
    
        # Sanity: ensure the cap skew is reflected in the center of mass being offset in +X
        com = cq.Shape.centerOfMass(solid)
        assert com.x > 0.0, f"Center of mass X: expected > 0 due to skew, got {com.x:.3f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00998300/gpt_generated.stl')
