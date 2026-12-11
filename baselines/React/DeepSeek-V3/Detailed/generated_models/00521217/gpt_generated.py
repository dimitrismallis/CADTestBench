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
        large_diameter = 0.059646
        large_height = 0.750036
        small_diameter = large_diameter / 2
        small_height = large_height * 5
    
        # Create the large cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(large_height, large_diameter/2)
            # Position workplane at bottom face and offset downward
            .faces("<Z")
            .workplane(offset=-large_height/2)
            .cylinder(small_height, small_diameter/2)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00521217/gpt_generated.stl')
