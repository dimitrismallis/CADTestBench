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
        # Pipe dimensions
        outer_width = 40    # outer width (X)
        outer_height = 30   # outer height (Y)
        wall_thickness = 3  # wall thickness
        pipe_length = 200   # length of the pipe (Z)
    
        inner_width = outer_width - 2 * wall_thickness
        inner_height = outer_height - 2 * wall_thickness
    
        # Create the outer rectangular solid
        outer = cq.Workplane("XY").rect(outer_width, outer_height).extrude(pipe_length)
    
        # Cut out the inner rectangular channel through the full length
        pipe = outer.faces(">Z").workplane().rect(inner_width, inner_height).cutThruAll()
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670259/gpt_generated.stl')
