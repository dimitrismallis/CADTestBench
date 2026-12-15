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
        # Create a trapezoid prism using the Sketch API's trapezoid function
    
        # Define trapezoid parameters
        width = 10  # Width of the trapezoid at the base
        height = 8  # Height of the trapezoid
        extrude_height = 15  # Height of the extrusion
    
        # Create the trapezoid sketch
        # Note: The trapezoid function creates an isosceles trapezoid with the given width and height
        # The angle parameter affects the slope of the sides
        sketch = cq.Sketch().trapezoid(width, height, 110)  # 110 degree angle for sloped sides
    
        # Place the sketch on a workplane and extrude it to create the prism
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00985494/gpt_generated.stl')
