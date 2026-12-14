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
        length = 1.5
        width = 0.016304
        height = 1.22283
        hole_d = 0.130435
        hole_spacing = 0.195652
        first_hole_from_left = 0.433378
        num_holes = 3
    
        # Calculate hole positions
        # All holes are at the same Y (centered in width)
        y_pos = 0  # since box is centered, Y=0 is center
        # X position is fixed for all holes (distance from left edge)
        x_pos = -length/2 + first_hole_from_left
        # Z positions: first hole, then spaced by hole_spacing
        z_start = -height/2 + hole_d/2 + 0.01  # ensure holes are not too close to bottom
        z_positions = [z_start + i*hole_spacing for i in range(num_holes)]
    
        # Create the box
        result = cq.Workplane("XY").box(length, width, height)
    
        # Drill holes
        for z in z_positions:
            result = (
                result
                .faces(">Y")
                .workplane(centerOption="CenterOfMass")
                .center(x_pos, z)
                .hole(hole_d)
            )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997373/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997373/gpt_generated.step')
