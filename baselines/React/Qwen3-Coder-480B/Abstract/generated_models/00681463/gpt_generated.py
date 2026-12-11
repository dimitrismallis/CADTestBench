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
        # Create a rectangular object with filleted edges
        # Start with a rectangle sketch on the XY plane
        result = (
            cq.Workplane("XY")
            .rect(20, 15)  # Rectangle with width 20mm and height 15mm
            .extrude(5)    # Extrude to create a 3D box with thickness 5mm
            .edges()       # Select all edges
            .fillet(2)     # Apply fillet with radius 2mm to round the edges
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00681463/gpt_generated.stl')
