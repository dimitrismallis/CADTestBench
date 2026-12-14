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
        # Create right triangular prism in ZX plane (X=right, Z=up, Y=into screen)
        prism = (
            cq.Workplane("ZX")  # XZ plane with Z vertical, X horizontal
            .moveTo(0, 0)       # Start at origin (X=0, Z=0)
            .lineTo(0.75, 0)    # Draw base along X axis (right)
            .lineTo(0, 0.75)    # Draw height along Z axis (up) - forms right angle
            .close()            # Complete the triangle
            .extrude(0.03)      # Extrude in Y direction (into screen)
            .translate((0, -0.015, 0))  # Center along Y axis (half of 0.03 thickness)
        )
        return prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00675092/gpt_generated.stl')
