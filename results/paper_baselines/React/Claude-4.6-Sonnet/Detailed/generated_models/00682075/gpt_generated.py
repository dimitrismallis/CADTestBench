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
        # Define the staircase profile dimensions
        # Base: 0.75 length, 0.5 height
        # Step 2: 0.50 length, 0.5 height
        # Step 3: 0.25 length, 0.5 height
    
        # Draw the closed staircase profile on XY plane
        # The profile is drawn as a closed wire representing the side view
        profile = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(0.75, 0)       # bottom of base
            .lineTo(0.75, 0.5)     # right side of base
            .lineTo(0.50, 0.5)     # step up to second level
            .lineTo(0.50, 1.0)     # right side of second step
            .lineTo(0.25, 1.0)     # step up to third level
            .lineTo(0.25, 1.5)     # right side of third step
            .lineTo(0.0, 1.5)      # top of third step
            .close()               # back to origin
        )
    
        # Extrude the profile by 0.25 units in Z direction
        result = profile.extrude(0.25)
    
        # Translate to the specified position (0.375, -0.25, -0.020659)
        result = result.translate((0.375, -0.25, -0.020659))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00682075/gpt_generated.stl')
