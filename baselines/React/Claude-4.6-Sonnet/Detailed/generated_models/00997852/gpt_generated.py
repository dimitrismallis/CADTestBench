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
        # Base rectangle: length=1.5, width=0.153061, height=0.918367
        base_length = 1.5
        base_width = 0.153061
        base_height = 0.918367
    
        # Second tier dimensions
        tier2_length = 1.43878
        tier2_width = 0.841837  # This is the second dimension of the sketch on top
        tier2_extrude = 0.229592
    
        # Create the base box
        result = (
            cq.Workplane("XY")
            .box(base_length, base_width, base_height, centered=(True, True, False))
            .faces(">Z")
            .workplane()
            .rect(tier2_length, tier2_width)
            .extrude(tier2_extrude)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997852/gpt_generated.stl')
