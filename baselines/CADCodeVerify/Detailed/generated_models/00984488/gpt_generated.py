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
        side = 0.86802
        height = 0.152284
        radius = side / 2
    
        # Start at bottom left of the square
        wp = cq.Workplane("XY")
        p0 = (-side/2, -side/2)
        p1 = (side/2, -side/2)
        p2 = (side/2, side/2)
        p3 = (-side/2, side/2)
    
        # Draw square up to top right
        profile = (
            wp.moveTo(*p0)
            .lineTo(*p1)
            .lineTo(*p2)
            # Draw semicircle from top right to top left
            .threePointArc((0, side/2 + radius), p3)
            # Close the square
            .lineTo(*p0)
            .close()
        )
    
        # Extrude the profile
        result = profile.extrude(height)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00984488/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00984488/gpt_generated.step')
