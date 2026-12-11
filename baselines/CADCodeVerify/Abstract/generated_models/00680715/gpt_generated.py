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
        ring_outer_radius = 10
        ring_inner_radius = 7
        extrusion_length = 40
    
        # Create the ring profile (two concentric circles)
        profile = (
            cq.Workplane("YZ")  # Use YZ so sweep goes along X
            .circle(ring_outer_radius)
            .circle(ring_inner_radius)
        )
    
        # Create the path along the x-axis
        path = cq.Workplane("XY").moveTo(-extrusion_length/2, 0).lineTo(extrusion_length/2, 0)
    
        # Sweep the ring profile along the path
        result = profile.sweep(path, multisection=False, isFrenet=True)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00680715/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00680715/gpt_generated.step')
