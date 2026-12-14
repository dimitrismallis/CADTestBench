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
        # Define parameters
        base_length = 100
        base_width = 60
        base_height = 20
    
        tier_length = 100  # same length as base
        tier_width = 30    # smaller width
        tier_height = 20   # same extrusion height
    
        hole_diameter = 10
    
        # Create base rectangle and extrude
        base = cq.Workplane("XY").rect(base_length, base_width).extrude(base_height)
    
        # Create tier on top of base at one end
        # Position the tier at the same level as the base top surface
        tier = (base.faces(">Z").workplane()
                .center(0, (base_width - tier_width) / 2)  # position at one end
                .rect(tier_length, tier_width)
                .extrude(tier_height))
    
        # Create hole through center of the entire structure
        # Start from the bottom face and go through both base and tier
        result = (tier.faces("<Z").workplane()
                  .center(0, (base_width - tier_width) / 2)  # align with tier center
                  .hole(hole_diameter, depth=base_height+tier_height))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00998843/gpt_generated.stl')
