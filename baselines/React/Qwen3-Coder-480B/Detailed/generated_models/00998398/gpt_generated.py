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
        extrude_length = 0.75
        mid_length = 0.234841
        bottom_length = 0.11742
        top_height = 0.204477
        bottom_height = 0.279461
        mid_shift = 0.004644
        bottom_shift = 0.002349
    
        # Calculate vertex coordinates
        top_vertex = (0, top_height)
        middle_right_vertex = (mid_length/2 + mid_shift, 0)
        bottom_right_vertex = (bottom_length/2 + bottom_shift, -bottom_height)
        bottom_left_vertex = (-bottom_length/2 + bottom_shift, -bottom_height)
        middle_left_vertex = (-mid_length/2 + mid_shift, 0)
    
        # Create the pentagon sketch
        pentagon = (
            cq.Workplane("XY")
            .moveTo(*top_vertex)
            .lineTo(*middle_right_vertex)
            .lineTo(*bottom_right_vertex)
            .lineTo(*bottom_left_vertex)
            .lineTo(*middle_left_vertex)
            .close()
        )
    
        # Extrude to create the prism
        prism = pentagon.extrude(extrude_length)
    
        return prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00998398/gpt_generated.stl')
