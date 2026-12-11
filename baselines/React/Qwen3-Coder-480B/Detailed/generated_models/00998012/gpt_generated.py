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
        base_length = 0.9375
        base_width = 1.5
        base_height = 0.375
    
        l_arm_thickness = 0.234375
        l_vertical_height = 0.328125
        l_extrude_height = 0.5  # Height to extrude the L-shape above base
    
        # Create the base rectangular block
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Create L-shaped profile on top of the base
        l_profile = (
            cq.Workplane("XY", origin=(0, 0, base_height/2))
            # Draw the L shape as a polygon
            # Start at bottom-left corner of base
            .moveTo(-base_length/2, -base_width/2)
            # Go around the L shape
            .lineTo(-base_length/2 + l_arm_thickness, -base_width/2)  # Right along bottom
            .lineTo(-base_length/2 + l_arm_thickness, -base_width/2 + l_vertical_height)  # Up
            .lineTo(-base_length/2 + base_length, -base_width/2 + l_vertical_height)  # Right
            .lineTo(-base_length/2 + base_length, -base_width/2 + l_arm_thickness)  # Down
            .lineTo(-base_length/2 + base_length, -base_width/2)  # Down to bottom
            .lineTo(-base_length/2, -base_width/2)  # Back to start
            .close()
        )
    
        # Extrude the L-profile
        l_extrusion = l_profile.extrude(l_extrude_height)
    
        # Union the L-shape with the base
        result = base.union(l_extrusion)
    
        # Center the entire structure vertically
        total_height = base_height + l_extrude_height
        result = result.translate((0, 0, -total_height/2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00998012/gpt_generated.stl')
