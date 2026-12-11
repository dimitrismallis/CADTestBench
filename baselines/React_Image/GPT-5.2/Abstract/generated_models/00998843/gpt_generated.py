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
        length = 80.0          # base length (X)
        base_width = 40.0      # base width (Y)
        upper_width = 22.0     # upper width (Y) smaller than base_width
        tier_h = 15.0          # height of each tier (Z)
        hole_d = 12.0          # through-hole diameter
    
        # Place upper block at one "end" of the base in the width direction (towards +Y edge)
        upper_y_shift = (base_width - upper_width) / 2.0  # centers upper footprint at y=+shift
    
        # --- Base block ---
        result = cq.Workplane("XY").rect(length, base_width).extrude(tier_h)
    
        # --- Upper block: same length, smaller width, placed at one end (in +Y) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, upper_y_shift)
            .rect(length, upper_width)
            .extrude(tier_h, combine=True)
        )
    
        # --- Hole through both tiers, centered on upper block footprint ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, upper_y_shift)
            .hole(hole_d)  # through-all since depth=None
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998843/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998843/gpt_generated.step')
