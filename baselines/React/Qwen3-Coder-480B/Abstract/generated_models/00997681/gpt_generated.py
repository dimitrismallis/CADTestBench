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
        # Create a sketch of a rectangle with filleted corners
        sketch = cq.Sketch()
    
        # Define rectangle dimensions
        length = 20
        width = 10
    
        # Create rectangle
        sketch = sketch.rect(length, width)
    
        # Apply fillets to two specific corners
        # Reset selection and select vertices at the positive Y edge (one of the longer edges)
        sketch = sketch.reset().vertices(">Y").fillet(2)
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(sketch).extrude(5)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997681/gpt_generated.stl')
