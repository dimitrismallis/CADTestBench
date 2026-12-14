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
        base_size = 20  # Size of the bottom square
        top_size = 15   # Size of the top square
        height = 5      # Extrusion height for both squares
    
        # Create the base square and extrude it
        base_sketch = cq.Sketch().rect(base_size, base_size)
        result = cq.Workplane("XY").placeSketch(base_sketch).extrude(height)
    
        # Create the top square, centered on the same position, and extrude it
        top_sketch = cq.Sketch().rect(top_size, top_size)
        result = result.faces(">Z").workplane().placeSketch(top_sketch).extrude(height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00676218/gpt_generated.stl')
