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
        # Base rectangle dimensions
        base_length = 1.5
        base_width = 0.153061
        base_height = 0.918367
    
        # Top tier rectangle dimensions
        tier_length = 1.43878
        tier_width = 0.841837  # Interpreted as width (Y) for the rectangle
        tier_height = 0.229592  # Extrude height
    
        # Create the base box
        result = (
            cq.Workplane("XY")
            .box(base_length, base_width, base_height, centered=True)
        )
    
        # Create the top tier, centered on the top face
        result = (
            result
            .faces(">Z").workplane()
            .rect(tier_length, tier_width, centered=True)
            .extrude(tier_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997852/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997852/gpt_generated.step')
