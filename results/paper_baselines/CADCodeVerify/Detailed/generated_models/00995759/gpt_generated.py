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
        length = 0.75
        width = 0.5
        height = 0.375
        semicircle_diameter = 0.5357
        semicircle_radius = semicircle_diameter / 2
    
        # 1. Create base rectangle and extrude
        base = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
        )
    
        # 2. Semi-circular cutout on +Y face (longer side)
        # The center of the semi-circle should be at (0, width/2, height/2)
        # We'll sketch on the +Y face, centered at the midpoint of the edge
        cutout = (
            base
            .faces(">Y")
            .workplane(centerOption="CenterOfMass")
            .center(0, 0)  # already at center of face
            .moveTo(0, -semicircle_radius)  # move to flat edge of semi-circle
            .threePointArc((semicircle_radius, 0), (0, semicircle_radius))
            .threePointArc((-semicircle_radius, 0), (0, -semicircle_radius))
            .close()
            .extrude(-length, combine="cut")  # cut through the part
        )
    
        return cutout
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00995759/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00995759/gpt_generated.step')
