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
        # Parameters for the rectangular pipe
        outer_width = 40.0    # outer width (X direction)
        outer_depth = 30.0    # outer depth (Y direction)
        height = 60.0         # length/height of the pipe (Z direction)
        wall_thickness = 4.0  # wall thickness
    
        inner_width = outer_width - 2 * wall_thickness
        inner_depth = outer_depth - 2 * wall_thickness
    
        # Create the outer rectangular profile and extrude
        pipe = (
            cq.Workplane("XY")
            .rect(outer_width, outer_depth)
            .extrude(height)
            # Cut the inner rectangular hole through the pipe
            .faces(">Z")
            .workplane()
            .rect(inner_width, inner_depth)
            .cutThruAll()
        )
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670256/gpt_generated.stl')
