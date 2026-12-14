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
        size = 10
        extrude_height = 2
    
        # Create combined sketch with square and triangle
        sketch = (
            cq.Sketch()
            # Square base
            .rect(size, size, tag='base')
            # Triangle on top (connected to square)
            .segment((-size/2, size/2), (size/2, size/2))  # top edge
            .segment((size/2, -size/2))  # down to bottom right
            .close()  # complete triangle
            .assemble()  # combine all elements into faces
        )
    
        # Extrude the combined sketch
        result = (
            cq.Workplane("XY")
            .placeSketch(sketch)
            .extrude(extrude_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00672359/gpt_generated.stl')
