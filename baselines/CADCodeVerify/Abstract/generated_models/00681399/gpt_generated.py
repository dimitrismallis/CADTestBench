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
        block_size = 40      # mm (square block side)
        block_height = 20    # mm (block thickness)
        hole_diameter = 20   # mm (pipe/hole inner diameter)
        pipe_outer_diameter = 24  # mm (pipe outer diameter, slightly bigger than hole)
        pipe_height = 18     # mm (pipe height, almost as tall as block)
    
        # 1. Create the square block
        block = cq.Workplane("XY").box(block_size, block_size, block_height, centered=True)
    
        # 2. Cut a centered circular hole through the block
        block_with_hole = (
            block
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        # 3. Sketch an annulus (ring) on the top face and extrude it upwards
        pipe = (
            block_with_hole
            .faces(">Z")
            .workplane()
            .circle(pipe_outer_diameter / 2)
            .circle(hole_diameter / 2)
            .extrude(pipe_height)
        )
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00681399/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00681399/gpt_generated.step')
