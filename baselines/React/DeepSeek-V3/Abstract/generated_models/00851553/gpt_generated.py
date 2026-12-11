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
        # Define base dimensions
        width = 20  # Width of the workbench top
        length = width * 3  # Length is 3x width
        depth = width  # Depth equals width
    
        # Create hollow workbench top with fillets
        workbench = (
            cq.Workplane("XY")
            .box(length, width, depth)  # Create solid box
            .faces(">Z")
            .shell(-2)  # Hollow out with 2mm walls
            .edges("|Z").fillet(1)  # Round vertical edges
        )
    
        # Add legs (thicker than before)
        leg_width = width / 2.5  # Increased thickness
        leg_length = leg_width * 3
        leg_depth = depth * 1.5  # Legs extend below the workbench
    
        # Left leg with fillets
        left_leg = (
            cq.Workplane("XY")
            .transformed(offset=(-length/2 + leg_width/2, 0, -depth/2 - leg_depth/2))
            .box(leg_width, leg_length, leg_depth)
            .edges("|Z").fillet(1)  # Round vertical edges
        )
    
        # Right leg with fillets
        right_leg = (
            cq.Workplane("XY")
            .transformed(offset=(length/2 - leg_width/2, 0, -depth/2 - leg_depth/2))
            .box(leg_width, leg_length, leg_depth)
            .edges("|Z").fillet(1)  # Round vertical edges
        )
    
        # Add connecting rod (positioned more accurately)
        rod_diameter = leg_width * 0.8
        rod = (
            cq.Workplane("XY")
            .transformed(offset=(0, 0, -depth - leg_depth + rod_diameter/2 + 2))  # Adjusted position
            .circle(rod_diameter/2)
            .extrude(length - 2*leg_width)  # Rod spans between legs
        )
    
        # Combine all parts
        final_result = workbench.union(left_leg).union(right_leg).union(rod)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00851553/gpt_generated.stl')
