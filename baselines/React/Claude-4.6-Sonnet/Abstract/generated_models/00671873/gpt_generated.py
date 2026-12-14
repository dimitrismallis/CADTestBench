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
        # Parameters for the two-step pedestal
        # Base rectangle (larger, bottom step)
        base_width = 100.0
        base_height = 30.0
    
        # Top rectangle (smaller, second step)
        top_width = 60.0
        top_height = 30.0
    
        # Extrusion depth
        depth = 80.0
    
        # The profile is drawn in the XY plane (side view)
        # Base is centered at x=0, starts at y=0
        # Top step is centered at x=0, sits on top of base
    
        # Profile points (going around the outline clockwise from bottom-left):
        # Bottom-left of base -> bottom-right of base -> 
        # right side of base up to step -> right side of top step ->
        # top-right of top -> top-left of top ->
        # left side of top step down -> left side of base down -> close
    
        half_base = base_width / 2.0
        half_top = top_width / 2.0
    
        profile = (
            cq.Workplane("XY")
            .moveTo(-half_base, 0)                          # bottom-left of base
            .lineTo(half_base, 0)                           # bottom-right of base
            .lineTo(half_base, base_height)                 # top-right of base (step ledge right)
            .lineTo(half_top, base_height)                  # inner right step
            .lineTo(half_top, base_height + top_height)     # top-right of top step
            .lineTo(-half_top, base_height + top_height)    # top-left of top step
            .lineTo(-half_top, base_height)                 # inner left step
            .lineTo(-half_base, base_height)                # top-left of base (step ledge left)
            .close()
        )
    
        # Extrude the profile along Z axis
        result = profile.extrude(depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00671873/gpt_generated.stl')
