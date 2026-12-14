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
        # Parameters (all in units as given)
        length = 0.848067
        width = 0.197368
        dia_small = 0.157782
        dia_large = 0.196626
        hole_dia = 0.094737
        thickness = 0.04  # Reasonable wrench thickness
    
        # Rectangle runs from -length/2 to +length/2 along X
        rect_x0 = -length/2
        rect_x1 = length/2
        y0 = 0
    
        # Circle centers
        small_circ_center = (rect_x0, y0)
        large_circ_center = (rect_x1, y0)
    
        # The rectangle should not overlap the circles, so its ends are inset by the circle radii
        rect_start_x = rect_x0 + dia_small/2
        rect_end_x = rect_x1 - dia_large/2
    
        # Start with the rectangle (shortened)
        result = (
            cq.Workplane("XY")
            .moveTo(rect_start_x, -width/2)
            .lineTo(rect_end_x, -width/2)
            .lineTo(rect_end_x, width/2)
            .lineTo(rect_start_x, width/2)
            .close()
            # Add circles at each end
            .moveTo(*small_circ_center)
            .circle(dia_small/2)
            .moveTo(*large_circ_center)
            .circle(dia_large/2)
            .extrude(thickness)
        )
    
        # Drill holes at each end
        result = (
            result
            .faces(">Z").workplane(centerOption="ProjectedOrigin")
            .pushPoints([small_circ_center, large_circ_center])
            .hole(hole_dia)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997229/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997229/gpt_generated.step')
