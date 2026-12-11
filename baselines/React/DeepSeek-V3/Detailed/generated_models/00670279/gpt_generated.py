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
        height = 0.26068
        outer_diameter = 1.5
        inner_diameter = outer_diameter - (0.013033 * 2)  # reduced from both sides
        extrusion_length = 1.0  # arbitrary length for extrusion along Y-axis
    
        # Create ring profile in XZ plane (perpendicular to Y)
        ring_profile = (
            cq.Workplane("XZ")
            .circle(outer_diameter/2)
            .circle(inner_diameter/2)
            .extrude(extrusion_length)  # extrude along Y-axis
        )
    
        return ring_profile
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670279/gpt_generated.stl')
