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
        height = 0.6
        diameter = 1.5
        radius = diameter / 2
        shell_thickness = -0.075  # negative for inward shell
    
        # Create cylinder centered at origin
        cyl = cq.Workplane("XY").cylinder(height, radius)
    
        # Shell the top face inward (remove top face)
        shelled = cyl.faces(">Z").shell(shell_thickness)
    
        # Move so base is at z=0 and centered at origin
        result = shelled.translate((0, 0, height / 2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520675/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520675/gpt_generated.step')
