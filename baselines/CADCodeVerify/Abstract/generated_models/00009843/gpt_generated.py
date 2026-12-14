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
        # Parameters
        base_w = 40
        base_d = 20
        base_h = 4
    
        rect2_w = base_w - 6  # 3mm less on each side
        rect2_d = base_d
        rect2_h = 4
    
        trap_top_w = rect2_w + 4  # 2mm more on each side than rect2
        trap_bot_w = rect2_w - 4  # 2mm less on each side than rect2
        trap_h = 6
    
        # Base rectangle
        result = (
            cq.Workplane("XY")
            .rect(base_w, base_d)
            .extrude(base_h)
        )
    
        # Second rectangle, slightly smaller width, on top
        result = (
            result
            .faces(">Z").workplane()
            .rect(rect2_w, rect2_d)
            .extrude(rect2_h)
        )
    
        # Trapezoid on top, using loft between two rectangles of different widths
        # The bottom of the trapezoid is the smaller width, the top is the larger width
        result = (
            result
            .faces(">Z").workplane()
            .rect(trap_bot_w, rect2_d)
            .workplane(offset=trap_h)
            .rect(trap_top_w, rect2_d)
            .loft()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00009843/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00009843/gpt_generated.step')
