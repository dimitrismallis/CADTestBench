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
        height = 0.75
        diameter = 0.419231
        radius = diameter / 2
    
        # Create the base workplane
        result = (
            cq.Workplane("XY")
            # First circle at (-0.09259, -0.022198)
            .moveTo(-0.09259, -0.022198)
            .circle(radius)
            # Second circle at (0.082574, 0.01872)
            .moveTo(0.082574, 0.01872)
            .circle(radius)
            # Combine the circles and extrude as single solid
            .extrude(height, combine=True)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00671938/gpt_generated.stl')
