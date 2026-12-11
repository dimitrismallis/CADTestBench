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
        length = 1.08869
        width = 0.870954
        height = 0.108869
        fillet_radius = 0.217746
        hole_diameter = 0.195965
        hole_offset_from_left = 0.228625
    
        # Create the base rectangle
        tag = cq.Workplane("XY").rect(length, width)
    
        # Extrude to the specified height
        tag = tag.extrude(height)
    
        # Try a smaller fillet radius first to see if that's the issue
        safe_fillet_radius = min(fillet_radius, width/3)  # Ensure it's not too large
    
        # Apply fillet to the top edges (the horizontal edges of the top face)
        # Select the top face, then select the horizontal edges (parallel to X axis)
        tag = tag.faces(">Z").edges("|X").fillet(safe_fillet_radius)
    
        # Create the hole - positioned 0.228625 from left edge and near the top
        # We need to work on the top face to create the hole
        # Positioning the hole: 
        # X coordinate: -length/2 + hole_offset_from_left moves from center to desired offset
        # Y coordinate: Let's place it 0.1 units from the top
        hole_position_y = width/2 - 0.1  # 0.1 units from the top edge
        tag = tag.faces(">Z").workplane(centerOption="CenterOfMass").center(-length/2 + hole_offset_from_left, hole_position_y - width/2).hole(hole_diameter)
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670266/gpt_generated.stl')
