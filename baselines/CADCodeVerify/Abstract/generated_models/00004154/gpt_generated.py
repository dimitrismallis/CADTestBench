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
        width = 40
        height = 20
        corner_radius = 4
        thickness = 8
    
        # Create a rounded rectangle using Sketch API
        s = (
            cq.Sketch()
            .rect(width, height)
            .vertices().fillet(corner_radius)
        )
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(s).extrude(thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00004154/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00004154/gpt_generated.step')
