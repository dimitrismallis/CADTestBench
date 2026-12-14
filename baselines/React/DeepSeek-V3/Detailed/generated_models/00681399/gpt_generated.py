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
        block_length = 0.990099
        block_width = 0.415842
        block_height = 0.990099
        hole_diameter = 0.471867
        pipe_outer_diameter = 0.517113
        pipe_height = 0.334158
        translation = (0, -0.207921, 0.025308)
    
        # Create the base block
        result = (
            cq.Workplane("XY")
            .rect(block_length, block_width)
            .extrude(block_height)
        )
    
        # Add the hole
        result = (
            result.faces(">Z")
            .workplane()
            .circle(hole_diameter/2)
            .cutThruAll()
        )
    
        # Create the pipe (annular ring)
        pipe = (
            result.faces(">Z")
            .workplane()
            .circle(pipe_outer_diameter/2)
            .circle(hole_diameter/2)
            .extrude(pipe_height)
        )
    
        # Combine everything and apply final translation
        final_result = result.union(pipe).translate(translation)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00681399/gpt_generated.stl')
