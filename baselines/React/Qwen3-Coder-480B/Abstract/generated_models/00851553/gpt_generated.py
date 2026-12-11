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
        width = 50      # Width of workbench
        length = 150    # Length of workbench (3x width)
        thickness = 10  # Thickness of workbench top
    
        # Leg dimensions
        leg_width = 8     # Cross-section of legs
        leg_depth = 8     # Cross-section of legs  
        leg_height = 70   # Height of legs
    
        # Rod diameter
        rod_diameter = leg_width * 0.6
    
        # Create main workbench top
        workbench = cq.Workplane("XY").box(length, width, thickness)
    
        # Make it hollow using shell operation (2mm wall thickness)
        workbench = workbench.shell(-2)
    
        # Position legs at the sides (left and right)
        y_leg_pos = (width - leg_depth) / 2     # At the edges in Y direction
    
        # Left leg (negative Y)
        left_leg = cq.Workplane("XY").center(0, -y_leg_pos).box(leg_width, leg_depth, leg_height)
        left_leg = left_leg.translate((0, 0, -leg_height/2 - thickness/2))  # Position under workbench
    
        # Right leg (positive Y)
        right_leg = cq.Workplane("XY").center(0, y_leg_pos).box(leg_width, leg_depth, leg_height)
        right_leg = right_leg.translate((0, 0, -leg_height/2 - thickness/2))  # Position under workbench
    
        # Add connecting rod between legs at their bottom
        rod_z_pos = -leg_height/2 - thickness/2
        rod_length = 2 * y_leg_pos - leg_depth  # Distance between inner faces of legs
    
        # Create rod along Y axis, positioned at the bottom of the legs
        rod = cq.Workplane("XY").center(0, 0).workplane(offset=rod_z_pos).circle(rod_diameter/2).extrude(rod_length, both=True)
    
        # Combine everything
        final_model = workbench.union(left_leg).union(right_leg).union(rod)
    
        return final_model
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00851553/gpt_generated.stl')
