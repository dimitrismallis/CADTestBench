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
        square_size = 50  # Size of the square block
        cutout_radius = 20  # Radius of the circular cutout
    
        # Create sketch with square and circular cutout
        sketch = (
            cq.Sketch()
            .rect(square_size, square_size)
            .push([(square_size - cutout_radius, square_size - cutout_radius, 0)])  # Position for quadrant removal
            .circle(cutout_radius, mode="s")  # Subtract the circle
        )
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(sketch).extrude(10)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00685823/gpt_generated.stl')
