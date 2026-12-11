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
        square_size = 20
        semicircle_radius = square_size / 2
        extrusion_height = 5
    
        # Start at the bottom left of the square
        half = square_size / 2
        p0 = (-half, -half)
        p1 = (half, -half)
        p2 = (half, half)
        p3 = (-half, half)
    
        # The semicircle will be attached to the top edge (from p2 to p3)
        # The center of the semicircle is at (0, half)
        # The arc goes from p2 to p3, passing through the top center
    
        result = (
            cq.Workplane("XY")
            .moveTo(*p0)
            .lineTo(*p1)
            .lineTo(*p2)
            .threePointArc((0, half + semicircle_radius), p3)
            .lineTo(*p0)
            .close()
            .extrude(extrusion_height)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00984488/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00984488/gpt_generated.step')
