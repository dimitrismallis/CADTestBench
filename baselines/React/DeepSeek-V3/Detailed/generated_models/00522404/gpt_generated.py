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
        # Create the square base on X-Z plane (front plane)
        pillar = (
            cq.Workplane("front")
            .rect(0.307377, 0.307377)  # X-Z dimensions
            .extrude(0.012295)  # Extrude along Y-axis
        )
    
        # Create the main pillar body (smaller rectangle)
        pillar = (
            pillar.faces(">Y")  # Select the face on positive Y side
            .workplane()  # Create new workplane
            .rect(0.307377, 0.184426)  # Same length, half width
            .extrude(0.737705)  # Extrude main body along Y-axis
        )
    
        return pillar
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00522404/gpt_generated.stl')
