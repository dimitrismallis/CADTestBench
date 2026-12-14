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
        # Parameters for the isosceles triangle
        base = 10.0
        height = 60.0
        extrusion = 5.0
    
        # Define the three vertices of the triangle, base centered at origin
        p1 = (-base/2, 0)
        p2 = (base/2, 0)
        p3 = (0, height)
    
        # Create the triangle as a closed wire using the Sketch API
        triangle = (
            cq.Sketch()
            .segment(p1, p2)
            .segment(p2, p3)
            .segment(p3, p1)
            .assemble()
        )
    
        # Place the sketch and extrude
        result = cq.Workplane("XY").placeSketch(triangle).extrude(extrusion)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520453/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520453/gpt_generated.step')
