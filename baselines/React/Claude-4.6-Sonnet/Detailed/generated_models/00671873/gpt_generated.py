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
        # Dimensions
        base_length = 0.75
        base_height = 0.284211
        step_length = 0.347368
        step_height = 0.135789
        extrude_depth = 0.658737  # the "width" dimension used for extrusion
    
        total_height = base_height + step_height
    
        # Build the 2D side profile as a closed wire in the XY plane
        # Profile is an L-shape (two-step pedestal viewed from the side)
        # Points going counter-clockwise:
        # Bottom-left -> Bottom-right -> up to base height on right ->
        # step in to step_length -> up to total height -> back to top-left -> close
    
        profile = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base_length, 0)
            .lineTo(base_length, base_height)
            .lineTo(step_length, base_height)
            .lineTo(step_length, total_height)
            .lineTo(0, total_height)
            .close()
        )
    
        # Extrude the profile along Z (which is the "width" direction)
        result = profile.extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00671873/gpt_generated.stl')
