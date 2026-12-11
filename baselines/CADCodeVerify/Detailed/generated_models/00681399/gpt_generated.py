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
        # Parameters
        block_length = 0.990099
        block_width = 0.415842
        block_height = 0.990099
    
        hole_diameter = 0.471867
        pipe_outer_diameter = 0.517113
        pipe_inner_diameter = hole_diameter
        pipe_height = 0.334158
    
        # Translation vector
        translation = (0, -0.207921, 0.025308)
    
        # 1. Create the square block, centered
        block = (
            cq.Workplane("XY")
            .box(block_length, block_width, block_height, centered=True)
        )
    
        # 2. Cut the central hole through the top face
        block_with_hole = (
            block
            .faces(">Z").workplane()
            .hole(hole_diameter)
        )
    
        # 3. Create the annulus (pipe wall) on the top face
        pipe = (
            block_with_hole
            .faces(">Z").workplane()
            .circle(pipe_outer_diameter / 2)
            .circle(pipe_inner_diameter / 2)
            .extrude(pipe_height)
        )
    
        # 4. Translate the entire assembly as specified
        result = pipe.translate(translation)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00681399/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00681399/gpt_generated.step')
