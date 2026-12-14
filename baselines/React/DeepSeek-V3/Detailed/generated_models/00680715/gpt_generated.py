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
        height = 0.00656
        wall_thickness = 0.203459
        extrusion_length = 2.0
    
        # Calculate inner diameter
        inner_diameter = outer_diameter - (2 * wall_thickness)
    
        # Create the ring by making outer cylinder and cutting inner hole
        ring = (
            cq.Workplane("YZ")  # Using YZ plane for extrusion along X
            .circle(outer_diameter/2)
            .circle(inner_diameter/2)
            .extrude(extrusion_length)  # Extrude along X-axis
        )
    
        # Position the ring so center aligns with midpoint of height
        ring = ring.translate((0, 0, -height/2))
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00680715/gpt_generated.stl')
