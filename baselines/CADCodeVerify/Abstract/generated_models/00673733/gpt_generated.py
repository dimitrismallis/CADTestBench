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
        # Parameters for the crescent
        outer_radius = 20
        inner_radius = 16
        offset = 10  # Offset of the inner circle to create the crescent
    
        # Draw the outer circle at (0,0)
        wp = cq.Workplane("XY").circle(outer_radius)
        # Draw the inner circle at (offset,0)
        wp = wp.center(offset, 0).circle(inner_radius)
        # Make a face with a hole (crescent shape)
        crescent_2d = wp
    
        # Extrude the 2D crescent to make it 3D
        result = crescent_2d.extrude(5)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00673733/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00673733/gpt_generated.step')
