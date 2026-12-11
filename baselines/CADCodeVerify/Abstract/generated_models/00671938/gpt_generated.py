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
        r = 10
        offset = 8  # distance between centers (less than 2*r for overlap)
    
        # Create a sketch with two overlapping circles
        s = (
            cq.Sketch()
            .push([ (0, 0) ]).circle(r)
            .push([ (offset, 0) ]).circle(r)
        )
    
        # Extrude the sketch to make a 3D object
        result = cq.Workplane("XY").placeSketch(s).extrude(10)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00671938/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00671938/gpt_generated.step')
