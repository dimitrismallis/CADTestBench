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
        length = 1.125
        width = 1.5
        height = 0.039474
        hole_d = 0.059211
        inset_x = 0.108553  # from left edge (length direction)
        inset_y = 0.098684  # from top/bottom edge (width direction)
    
        # Create the base rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
        )
    
        # Calculate hole positions (left side, top and bottom)
        # The origin is at the center of the rectangle
        x_hole = -length / 2 + inset_x
        y_hole_top = width / 2 - inset_y
        y_hole_bottom = -width / 2 + inset_y
    
        # Add the two holes
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(x_hole, y_hole_top), (x_hole, y_hole_bottom)])
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670454/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670454/gpt_generated.step')
