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
        vertical_width = 20
        vertical_height = 80
        horizontal_length = vertical_height / 4  # 1/4 of vertical height
        extrusion_depth = 2
    
        # Create a sketch with both rectangles forming a T-shape
        # Vertical rectangle centered at origin
        # Horizontal rectangle positioned at the top of the vertical rectangle
        sketch = (cq.Sketch()
                  .rect(vertical_width, vertical_height)  # Vertical part
                  .rect(horizontal_length, vertical_width).moved(cq.Location(cq.Vector(0, vertical_height/2 - vertical_width/2, 0))))  # Move horizontal part to top
    
        # Extrude the combined sketch
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrusion_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00998300/gpt_generated.stl')
