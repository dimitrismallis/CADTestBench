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
        length = 0.9
        width = 1.5
        height = 0.75
        hole_diameter = 0.45
        hole_offset = -0.075  # Offset towards the left (negative X)
    
        # Create the base box
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
            # Add the hole on the top face, offset in X by hole_offset
            .faces(">Z")
            .workplane()
            .center(hole_offset, 0)
            .hole(hole_diameter)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670231/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670231/gpt_generated.step')
