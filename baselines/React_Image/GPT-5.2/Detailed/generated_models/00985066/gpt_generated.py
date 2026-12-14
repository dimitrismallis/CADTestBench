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
        # Units: meters -> millimeters
        m = 1000.0
    
        # Plan dimensions
        col_len = 0.05 * m          # along X
        col_wid = 0.35 * m          # along Y
    
        horiz_len = 1.175 * m       # total span along X
        horiz_wid = 0.35 * m        # along Y
    
        # Heights
        col_h = 0.725 * m
        horiz_h = 0.025 * m
    
        # Place the "tabletop" at the top, and legs extend downward
        z_top = col_h
    
        # Derived: gap between uprights along X
        gap_x = horiz_len - 2 * col_len
        if gap_x <= 0:
            raise ValueError("Horizontal length must exceed twice column length to form a U-shape.")
    
        # Slightly thinner horizontal section in X than the uprights (per prompt)
        # (Here, interpreted as a slightly smaller X-thickness for the horizontal section if needed,
        # but since horizontal section length is given, we keep that; thickness difference not visible in plan.)
        # We'll keep the plan sizes as requested and focus on correct upside-down orientation.
    
        # Build on a workplane at the top (Z = col_h)
        wp_top = cq.Workplane("XY", origin=(0, 0, z_top))
    
        # Legs: footprints at the ends, extruded DOWN by col_h
        left_leg = (
            wp_top
            .rect(col_len, col_wid)
            .extrude(-col_h)
            .translate((-(horiz_len/2 - col_len/2), 0, 0))
        )
    
        right_leg = (
            wp_top
            .rect(col_len, col_wid)
            .extrude(-col_h)
            .translate(((horiz_len/2 - col_len/2), 0, 0))
        )
    
        # Top horizontal section: spans between outer ends; thickness = horiz_h, extruded DOWN from top plane
        # Footprint centered at origin; it represents the "tabletop" at the top.
        top_section = (
            wp_top
            .rect(horiz_len, horiz_wid)
            .extrude(-horiz_h)
        )
    
        result = top_section.union(left_leg).union(right_leg)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00985066/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00985066/gpt_generated.step')
