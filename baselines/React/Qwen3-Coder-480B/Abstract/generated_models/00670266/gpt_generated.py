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
        width = 50.0
        height = 80.0
        thickness = 5.0
        corner_radius = 10.0
        hole_diameter = 8.0
        hole_offset_from_top = 15.0
    
        # Create the tag body with rounded top corners
        # Using a simpler approach with rect and fillet
        tag = (
            cq.Workplane("XY")
            .rect(width, height)
            .extrude(thickness)
            .edges("|Z and >Y")  # Select vertical edges at the top
            .fillet(corner_radius)  # Round the top corners
        )
    
        # Add the hole slightly below the top edge
        tag_with_hole = (
            tag
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .center(0, -hole_offset_from_top)  # Move to hole position
            .hole(hole_diameter)  # Create the hole
        )
    
        return tag_with_hole
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670266/gpt_generated.stl')
