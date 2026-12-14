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
        height = 0.00656
        outer_diameter = 1.5
        inner_diameter = outer_diameter - 2 * 0.203459
    
        # Create the ring by making a cylinder and cutting out the center
        # The ring will be oriented along the X-axis
        ring = (
            cq.Workplane("YZ")
            .circle(outer_diameter/2)
            .circle(inner_diameter/2)
            .extrude(height/2, both=True)  # extrude half in each direction to center at origin
        )
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00680715/gpt_generated.stl')
