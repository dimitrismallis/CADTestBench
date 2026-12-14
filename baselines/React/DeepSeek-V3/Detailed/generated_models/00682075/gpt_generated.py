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
        # Create the side profile of the pedestal with equal step heights
        step_height = 0.5 / 3  # Each step is 1/3 of total height
        profile = (
            cq.Workplane("XZ")
            .moveTo(0, 0)          # Start at origin
            .hLine(0.75)           # Base rectangle (0.75 long)
            .vLine(step_height)    # First step height
            .hLine(-0.25)          # Second step (0.5 long)
            .vLine(step_height)    # Second step height
            .hLine(-0.25)          # Third step (0.25 long)
            .vLine(step_height)    # Third step height
            .close()               # Close the profile
        )
    
        # Extrude the profile to create the 3D model with constant width of 0.5
        pedestal = profile.extrude(0.5)
    
        # Translate to final position
        pedestal = pedestal.translate((0.375, -0.25, -0.020659))
    
        return pedestal
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00682075/gpt_generated.stl')
