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
        # Given dimensions (units as provided)
        rect_h = 0.2727275
        rect_len = 0.477273
        tri_base = 0.204545
        prism_width = 0.75  # extrude distance (+Z)
    
        # Derived / assumptions:
        # - The rectangle is centered on X=0 (symmetry).
        # - The triangle sits on top of the rectangle, centered on X=0.
        # - Triangle height is chosen so its apex aligns with the rectangle's outer top corners,
        #   creating a clean pentagon outline:
        #   apex x = 0, base half-width = tri_base/2, top corners at x = ±rect_len/2
        #   -> triangle side edges go from (±tri_base/2, rect_h) to (±rect_len/2, rect_h + tri_h)
        #   -> tri_h = rect_h *? Actually solved from slope to hit those points:
        #      (rect_len/2 - tri_base/2) in x over tri_h in y; any positive tri_h works,
        #      so we define tri_h as (rect_len - tri_base)/2 to give a reasonable proportion.
        tri_h = (rect_len - tri_base) / 2.0
    
        # Key points of the pentagon (counter-clockwise)
        xR = rect_len / 2.0
        xB = tri_base / 2.0
        y0 = 0.0
        y1 = rect_h
        y2 = rect_h + tri_h
    
        pts = [
            (-xR, y0),      # bottom-left
            ( xR, y0),      # bottom-right
            ( xR, y1),      # top-right of rectangle
            ( xB, y2),      # right "shoulder" up to apex line
            (-xB, y2),      # left "shoulder"
            (-xR, y1),      # top-left of rectangle
        ]
        # Note: This is actually a hexagon if we include both shoulders.
        # For a true pentagon, use a single apex point at top.
        # Adjust to: rectangle top corners connect to a single apex.
        pts_pent = [
            (-xR, y0),      # 1 bottom-left
            ( xR, y0),      # 2 bottom-right
            ( xR, y1),      # 3 top-right (rectangle)
            ( 0.0, y2),     # 4 apex
            (-xR, y1),      # 5 top-left (rectangle)
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(pts_pent)
            .close()
            .extrude(prism_width)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670105/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670105/gpt_generated.step')
