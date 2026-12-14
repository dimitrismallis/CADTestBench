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
        # Create the base rectangular prism
        prism = cq.Workplane("XY").box(1.5, 0.52105, 0.15789)
    
        # Calculate semi-circle radius (diameter/2)
        semi_circle_radius = 1.701232 / 2
    
        # Create the semi-circle cut
        result = (
            prism
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .center(0, 0)  # Center on the face
            .circle(semi_circle_radius)  # Create full circle
            .split(keepTop=True)  # Keep only top half (semi-circle)
            .val()  # Get the wire
        )
    
        # Now perform the cut operation
        result = prism.cut(result)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00006892/gpt_generated.stl')
