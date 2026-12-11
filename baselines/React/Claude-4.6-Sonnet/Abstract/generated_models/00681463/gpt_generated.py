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
        length = 80.0
        width = 50.0
        height = 20.0
        fillet_radius = 8.0
    
        # Create a sketch with a filleted rectangle
        sketch = (
            cq.Sketch()
            .rect(length, width)
            .vertices()
            .fillet(fillet_radius)
        )
    
        # Extrude the sketch to create a 3D object
        result = (
            cq.Workplane("XY")
            .placeSketch(sketch)
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00681463/gpt_generated.stl')
