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
        height = 0.09494
        outer_diameter = 1.5
        hole_diameter = 0.93038
    
        # Create the main cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(height, outer_diameter / 2)
        )
    
        # Drill the central hole through the cylinder
        result = (
            result
            .faces(">Z")
            .workplane()
            .hole(hole_diameter, depth=height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00003801/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00003801/gpt_generated.step')
