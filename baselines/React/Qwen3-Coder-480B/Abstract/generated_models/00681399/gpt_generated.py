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
        block_size = 50
        block_height = 30
        hole_diameter = 20
        pipe_outer_diameter = 26
        pipe_height = 28
    
        # Create the square block
        block = cq.Workplane("XY").rect(block_size, block_size).extrude(block_height)
    
        # Create a hole through the block
        block_with_hole = block.faces(">Z").workplane().circle(hole_diameter/2).cutThruAll()
    
        # Create annulus (ring) for the pipe on the top face of the block
        pipe_ring = (block_with_hole.faces(">Z")
                     .workplane()
                     .circle(pipe_outer_diameter/2)
                     .circle(hole_diameter/2)
                     .extrude(pipe_height))
    
        return pipe_ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00681399/gpt_generated.stl')
