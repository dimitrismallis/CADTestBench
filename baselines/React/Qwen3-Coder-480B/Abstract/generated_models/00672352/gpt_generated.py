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
        # Create a sketch of a rectangle
        sketch = cq.Sketch().rect(20, 15)
    
        # Extrude the sketch slightly (marginally)
        result = cq.Workplane("XY").placeSketch(sketch).extrude(2)
    
        # Add a small circular hole in the top right corner
        # The rectangle is centered, so top right corner is at (10, 7.5)
        hole_radius = 1.5
        result = result.faces(">Z").workplane().center(10, 7.5).hole(hole_radius * 2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00672352/gpt_generated.stl')
