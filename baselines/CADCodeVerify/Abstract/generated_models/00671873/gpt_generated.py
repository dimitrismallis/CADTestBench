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
        # Parameters for the pedestal
        base_length = 60   # X direction (width of base)
        base_height = 30   # Y direction (height of base)
        step_length = 40   # X direction (width of step)
        step_height = 20   # Y direction (height of step)
        depth = 40         # Z direction (extrusion depth)
    
        # Draw the side profile (2D) on XY plane
        # Start at (0,0), draw base rectangle, then step rectangle on top, offset to one side
        profile = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .hLine(base_length)
            .vLine(base_height)
            .hLine(-(base_length - step_length))
            .vLine(step_height)
            .hLine(-step_length)
            .vLine(-(base_height + step_height))
            .close()
        )
    
        # Extrude the profile to create the 3D pedestal
        result = profile.extrude(depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00671873/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00671873/gpt_generated.step')
