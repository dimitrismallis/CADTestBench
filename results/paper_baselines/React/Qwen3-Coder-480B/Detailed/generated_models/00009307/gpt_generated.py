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
        # Table dimensions
        table_length = 1.5
        table_width = 0.32143
        table_height = 0.064286
    
        # Leg dimensions
        leg_length = 0.064286
        leg_width = 0.32143
        leg_height = 0.47129
    
        # Create the table surface
        table = cq.Workplane("XY").box(table_length, table_width, table_height)
    
        # Calculate leg positions (1/3 from each end)
        # Table spans from -0.75 to +0.75 in X direction
        # Legs should be at 1/3 points: -0.5 and +0.5
        leg_x_position_left = -table_length/6  # -1.5/6 = -0.25
        leg_x_position_right = table_length/6   # 1.5/6 = 0.25
    
        # Create left leg (positioned at bottom of table)
        left_leg = cq.Workplane("XY", origin=(leg_x_position_left, 0, -leg_height/2 - table_height/2)).box(leg_length, leg_width, leg_height)
    
        # Create right leg (positioned at bottom of table)
        right_leg = cq.Workplane("XY", origin=(leg_x_position_right, 0, -leg_height/2 - table_height/2)).box(leg_length, leg_width, leg_height)
    
        # Combine all parts
        result = table.union(left_leg).union(right_leg)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00009307/gpt_generated.stl')
