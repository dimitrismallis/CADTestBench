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
        length = 60
        width = 30
        height = 8
        fillet_radius = 5
    
        # Create a sketch of a rectangle with filleted corners
        sketch = (
            cq.Sketch()
            .rect(length, width)
            .vertices()
            .fillet(fillet_radius)
        )
    
        # Extrude the sketch to create the 3D object
        result = cq.Workplane("XY").placeSketch(sketch).extrude(height)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00681463/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00681463/gpt_generated.step')
