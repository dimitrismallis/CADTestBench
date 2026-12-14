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
        # Define the right triangle vertices
        pts = [(0, 0), (30, 0), (0, 20)]
        # Create a sketch of the triangle
        tri_sketch = (
            cq.Sketch()
            .polygon(pts)
        )
        # Extrude the triangle by 2mm
        result = cq.Workplane("XY").placeSketch(tri_sketch).extrude(2)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00675092/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00675092/gpt_generated.step')
