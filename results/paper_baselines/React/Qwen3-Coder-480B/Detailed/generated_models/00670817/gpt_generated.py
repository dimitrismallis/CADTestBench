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
        # Parameters
        outer_diameter = 1.5
        inner_diameter = 0.738636
        height = 0.113636
    
        # Create the main cylinder
        result = (
            cq.Workplane("XY")
            .circle(outer_diameter / 2)  # Circle with radius = diameter/2
            .extrude(height)
        )
    
        # Add the central hole
        result = result.faces(">Z").workplane().hole(inner_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670817/gpt_generated.stl')
