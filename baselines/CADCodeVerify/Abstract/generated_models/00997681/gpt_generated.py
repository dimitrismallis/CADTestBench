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
        length = 80
        width = 30
        height = 8
        fillet_radius = 8
    
        # Rectangle corners (starting from bottom left, counterclockwise)
        # We'll round the two corners on the bottom (long edge)
        # So, bottom left and bottom right will be arcs
    
        # Calculate points for the profile
        # Start at (left, bottom+radius)
        p0 = (-length/2, -width/2 + fillet_radius)
        # Arc to (left+radius, bottom)
        p1 = (-length/2 + fillet_radius, -width/2)
        # Line to (right - radius, bottom)
        p2 = (length/2 - fillet_radius, -width/2)
        # Arc to (right, bottom+radius)
        p3 = (length/2, -width/2 + fillet_radius)
        # Line to (right, top)
        p4 = (length/2, width/2)
        # Line to (left, top)
        p5 = (-length/2, width/2)
        # Close back to p0
    
        wp = (
            cq.Workplane("XY")
            .moveTo(*p0)
            .threePointArc(p1, p2)
            .threePointArc(p3, p4)
            .lineTo(*p5)
            .close()
            .extrude(height)
        )
        return wp
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997681/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997681/gpt_generated.step')
