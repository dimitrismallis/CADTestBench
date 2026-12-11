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
        # Main workbench top
        top_length = 1.05974
        top_width = 0.362338
        top_height = 0.362338
    
        # Hollow center
        hollow_length = 0.954546
        hollow_width = 0.261039
        hollow_depth = 0.314632
    
        # Legs
        leg_length = 0.041039
        leg_width = 0.136796
        leg_height = 0.314632
    
        # Connecting rod
        rod_diameter = 0.108522
    
        # Create main workbench top
        workbench = cq.Workplane("XY").box(top_length, top_width, top_height)
    
        # Create hollow center - only cut to specified depth from top
        hollow = cq.Workplane("XY").box(hollow_length, hollow_width, hollow_depth)
        # Position the hollow cut so it only goes down to the specified depth
        hollow = hollow.translate((0, 0, (top_height - hollow_depth) / 2))
        workbench = workbench.cut(hollow)
    
        # Position legs at the ends along the length axis
        leg_x_pos = (top_length - leg_length) / 2
    
        # Left leg
        left_leg = cq.Workplane("XY").box(leg_length, leg_width, leg_height)
        left_leg = left_leg.translate((-leg_x_pos, 0, -top_height/2 - leg_height/2))
    
        # Right leg
        right_leg = cq.Workplane("XY").box(leg_length, leg_width, leg_height)
        right_leg = right_leg.translate((leg_x_pos, 0, -top_height/2 - leg_height/2))
    
        # Combine legs with workbench
        workbench = workbench.union(left_leg).union(right_leg)
    
        # Add connecting rod between legs near their bottom ends
        # Calculate distance between legs (center to center)
        rod_length = 2 * leg_x_pos
        # Position rod near the bottom of the legs for better stability
        rod_z_pos = -top_height/2 - leg_height + rod_diameter/3  # Closer to bottom
    
        rod = cq.Workplane("XY").cylinder(rod_length, rod_diameter/2, direct=(1, 0, 0))
        rod = rod.translate((0, 0, rod_z_pos))
    
        workbench = workbench.union(rod)
    
        return workbench
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00851553/gpt_generated.stl')
