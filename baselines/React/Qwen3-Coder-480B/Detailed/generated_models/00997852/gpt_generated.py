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
        # Base dimensions
        base_length = 1.5
        base_width = 0.153061
        base_height = 0.918367
    
        # Tier dimensions
        tier_length = 1.43878
        tier_width = 0.841837  # This is different from base width
        tier_height = 0.229592
    
        # Create the base rectangle
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Create the tier on top of the base
        tier = base.faces(">Z").workplane().rect(tier_length, tier_width).extrude(tier_height)
    
        # Combine base and tier
        result = base.union(tier)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997852/gpt_generated.stl')
