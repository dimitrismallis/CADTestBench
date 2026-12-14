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
        # Define dimensions
        rect_length = 60  # Length of the rectangle
        rect_width = 30   # Width of the rectangle
        semi_hex_length = (2/3) * rect_length  # Length of semi-hexagon
    
        # Calculate semi-hexagon points
        hex_side = semi_hex_length / 2  # Since a semi-hexagon has two equal sides
        hex_height = hex_side * math.sqrt(3)/2  # Height of equilateral triangle
    
        # Create sketch
        sketch = (
            cq.Sketch()
            # Draw rectangle
            .rect(rect_length, rect_width)
            # Move to one end of rectangle for semi-hexagon
            .push([(-rect_length/2, 0)])
            # Draw semi-hexagon (three points: left, top, right)
            .segment((0, 0), (0, hex_height))
            .segment((0, hex_height), (semi_hex_length, hex_height))
            .segment((semi_hex_length, hex_height), (semi_hex_length, 0))
            .close()
        )
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(sketch).extrude(10)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00996368/gpt_generated.stl')
