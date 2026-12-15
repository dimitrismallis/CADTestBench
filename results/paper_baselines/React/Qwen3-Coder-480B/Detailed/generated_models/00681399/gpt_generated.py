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
        # Define dimensions
        block_length = 0.990099
        block_width = 0.415842
        block_height = 0.990099
    
        hole_diameter = 0.471867
        annulus_outer_diameter = 0.517113
        pipe_height = 0.334158
    
        translation_vector = (0, -0.207921, 0.025308)
    
        # Create the square block
        block = cq.Workplane("XY").box(block_length, block_width, block_height)
    
        # Create the hole in the center of the top face
        with_hole = (
            block
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .circle(hole_diameter / 2)  # Draw circle for hole
            .cutBlind(-block_height)  # Negative extrusion through entire block
        )
    
        # Create the hollow pipe (annulus) on top
        pipe = (
            cq.Workplane("XY")
            .center(0, 0)
            .circle(annulus_outer_diameter / 2)  # Outer circle
            .circle(hole_diameter / 2)  # Inner circle (same as hole)
            .extrude(pipe_height)
            .translate((0, 0, block_height/2))  # Position on top of block
        )
    
        # Combine block with hole and pipe
        result = with_hole.union(pipe)
    
        # Translate the entire assembly
        final_result = result.translate(translation_vector)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00681399/gpt_generated.stl')
