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
        hole_radius = hole_diameter / 2
    
        pipe_outer_diameter = 0.517113
        pipe_outer_radius = pipe_outer_diameter / 2
        pipe_inner_radius = hole_radius  # inner matches hole
    
        pipe_height = 0.334158
    
        translation = (0, -0.207921, 0.025308)
    
        # Step 1: Create the square block
        block = (
            cq.Workplane("XY")
            .box(block_length, block_width, block_height)
        )
    
        # Step 2: Create the circular hole (negative extrusion from top surface)
        block_with_hole = (
            block
            .faces(">Z")
            .workplane()
            .circle(hole_radius)
            .cutBlind(block_height)  # cut through the entire block height
        )
    
        # Step 3: Create the annulus pipe on top of the block
        # The annulus has inner radius = hole_radius, outer radius = pipe_outer_radius
        # Extrude upward by pipe_height
        result = (
            block_with_hole
            .faces(">Z")
            .workplane()
            .circle(pipe_outer_radius)
            .circle(pipe_inner_radius)
            .extrude(pipe_height)
        )
    
        # Step 4: Translate the entire assembly
        result = result.translate(translation)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00681399/gpt_generated.stl')
