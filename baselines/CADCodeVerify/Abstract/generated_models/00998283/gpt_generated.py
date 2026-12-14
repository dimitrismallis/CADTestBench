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
        # Trapezium parameters
        base_width = 20.0   # bottom base
        top_width = 10.0    # top base
        height = 8.0        # vertical height of trapezium
        length = 100.0      # extrusion length
    
        # Create isosceles trapezium sketch (centered)
        sketch = (
            cq.Sketch()
            .trapezoid(base_width, top_width, height)
        )
    
        # Place sketch on XY and extrude along Z
        result = (
            cq.Workplane("XY")
            .placeSketch(sketch)
            .extrude(length)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998283/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998283/gpt_generated.step')
