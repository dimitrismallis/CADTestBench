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
        # Base cylinder
        base_diameter = 0.567213
        base_height = 0.5625
    
        # Top cylinder (half diameter)
        top_diameter = 0.266022
        top_height = 0.1875
    
        # Create the model
        result = (
            cq.Workplane("XY")
            .circle(base_diameter/2)  # Convert diameter to radius
            .extrude(base_height)
            .faces(">Z")  # Select top face
            .workplane()  # Create new workplane on top face
            .circle(top_diameter/2)  # Half diameter circle
            .extrude(top_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00995843/gpt_generated.stl')
