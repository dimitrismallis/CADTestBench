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
        # Trapezoid parameters
        width = 40      # bottom width
        top_width = 20  # top width
        height = 20     # trapezoid height (in sketch plane)
        prism_depth = 15  # extrusion depth
    
        # Calculate angle for the trapezoid
        angle = math.degrees(math.atan2(width - top_width, 2 * height))
    
        # Create trapezoid sketch and extrude
        s = cq.Sketch().trapezoid(width, height, angle)
        result = cq.Workplane("XY").placeSketch(s).extrude(prism_depth)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00675952/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00675952/gpt_generated.step')
