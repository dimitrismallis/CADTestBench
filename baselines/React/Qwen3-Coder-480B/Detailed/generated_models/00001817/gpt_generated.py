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
        table_length = 1.20302
        table_width = 0.55872
        table_height = 0.020134
    
        # Leg dimensions
        leg_size = 0.060403
        leg_height = 0.75
    
        # Create table top
        table_top = cq.Workplane("XY").box(table_length, table_width, table_height)
    
        # Calculate leg positions (at corners of table top)
        # Positions are relative to center of table top
        half_length = table_length / 2
        half_width = table_width / 2
        leg_offset = leg_size / 2  # Offset so legs are inside the table corners
    
        # Leg positions (x, y) relative to table center
        leg_positions = [
            (half_length - leg_offset, half_width - leg_offset),    # Front right
            (half_length - leg_offset, -half_width + leg_offset),   # Back right
            (-half_length + leg_offset, half_width - leg_offset),   # Front left
            (-half_length + leg_offset, -half_width + leg_offset)   # Back left
        ]
    
        # Create legs and position them
        table_with_legs = table_top
    
        for pos_x, pos_y in leg_positions:
            # Create leg centered at origin, then move to position and lower it to table bottom
            leg = (
                cq.Workplane("XY")
                .box(leg_size, leg_size, leg_height)
                .translate((pos_x, pos_y, -table_height/2 - leg_height/2))
            )
            table_with_legs = table_with_legs.union(leg)
    
        return table_with_legs
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00001817/gpt_generated.stl')
