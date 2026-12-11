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
        side_length = 10
        extrude_height = 2
    
        # Create the sketch as a single continuous shape
        sketch = (
            cq.Sketch()
            # Start at origin
            .segment((0, 0), (side_length, 0), tag="bottom")  # Bottom edge of square
            .segment((side_length, 0), (side_length, side_length), tag="right")  # Right edge of square
            .segment((side_length, side_length), (0, side_length), tag="top")  # Top edge of square
            # Continue from top-left corner to create triangle
            .segment((0, side_length), (0, 2 * side_length), tag="triangle_leg")  # Upward leg of triangle
            .segment((0, 2 * side_length), (side_length, side_length), tag="hypotenuse")  # Hypotenuse back to top-right of square
            .close()  # Close the shape
            .assemble()
        )
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00672359/gpt_generated.stl')
