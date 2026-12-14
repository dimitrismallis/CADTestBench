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
        width = 60.0      # bottom width of trapezoid
        height = 30.0     # height of trapezoid
        base_angle = 70.0 # degrees, base angle of trapezoid
        thickness = 3.0   # extrusion thickness
    
        # Create trapezoid sketch and extrude
        trapezoid_sketch = cq.Sketch().trapezoid(width, height, base_angle)
        result = cq.Workplane("XY").placeSketch(trapezoid_sketch).extrude(thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00999141/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00999141/gpt_generated.step')
