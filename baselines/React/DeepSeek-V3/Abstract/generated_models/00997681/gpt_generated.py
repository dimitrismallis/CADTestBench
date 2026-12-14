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
        # Create a sketch of the rectangle
        sketch = (
            cq.Sketch()
            .rect(100, 50)  # 100mm long, 50mm wide
            .vertices(">Y")  # Select top two vertices
            .fillet(10)      # Apply 10mm fillet
        )
    
        # Extrude the sketch to create 3D object
        result = cq.Workplane("XY").placeSketch(sketch).extrude(20)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997681/gpt_generated.stl')
