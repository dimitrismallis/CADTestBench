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
        # Define parameters
        length = 50.0
        width = 30.0
        height = 10.0
        corner_radius = 5.0
        hole_diameter = 3.0
    
        # Create a sketch of a rectangle
        sketch = (
            cq.Sketch()
            .rect(length, width)
            .vertices(">X and >Y")  # Select top-right corner
            .fillet(corner_radius)
            .reset()
            .vertices(">X and <Y")  # Select bottom-right corner
            .fillet(corner_radius)
            .reset()
        )
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(sketch).extrude(height)
    
        # Create two small circular holes on the same side as the rounded corners (right side)
        # Position holes near the rounded corners
        hole_offset_from_center = width/2 - corner_radius - 1.5
    
        result = (
            result
            .faces(">X")  # Select the right face where corners were rounded
            .workplane()
            .pushPoints([
                (0, hole_offset_from_center),    # Near top rounded corner
                (0, -hole_offset_from_center)    # Near bottom rounded corner
            ])
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00986712/gpt_generated.stl')
