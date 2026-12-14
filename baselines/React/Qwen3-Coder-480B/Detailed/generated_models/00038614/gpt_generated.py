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
        outer_length = 1.5
        padding = 0.17649
        inner_length = outer_length - 2 * padding
        height = 0.00265
    
        # Create a sketch for the frame profile
        sketch = (cq.Sketch()
                  .rect(outer_length, outer_length)
                  .rect(inner_length, inner_length, mode='s'))  # 's' for subtract
    
        # Extrude the sketch
        frame = cq.Workplane("XY").placeSketch(sketch).extrude(height)
    
        return frame
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00038614/gpt_generated.stl')
