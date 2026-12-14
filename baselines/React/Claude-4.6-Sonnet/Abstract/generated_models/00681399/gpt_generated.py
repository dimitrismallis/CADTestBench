import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        block_size = 40       # square block side length
        block_height = 20     # square block height
        hole_diameter = 16    # diameter of the hole through the block
        hole_radius = hole_diameter / 2
    
        pipe_inner_radius = hole_radius          # inner radius of annulus = hole radius
        pipe_outer_radius = hole_radius + 3      # outer radius slightly bigger (3mm wall)
        pipe_height = 18                         # pipe extrusion height (almost same as block)
    
        # Step 1: Create the square block
        result = cq.Workplane("XY").rect(block_size, block_size).extrude(block_height)
    
        # Step 2: Cut a circular hole through the center of the square block
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(hole_radius)
            .cutThruAll()
        )
    
        # Step 3: Sketch an annulus on the top surface of the square block and extrude it upward
        # An annulus is a ring: outer circle minus inner circle
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(pipe_outer_radius)   # outer circle
            .circle(pipe_inner_radius)   # inner circle (creates annulus when both pending)
            .extrude(pipe_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00681399/gpt_generated.stl')
