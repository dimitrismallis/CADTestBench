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
        table = cq.Workplane("XY").box(table_length, table_width, table_height)
    
        # Calculate leg positions (corners of table top)
        x_offset = (table_length/2) - (leg_size/2)
        y_offset = (table_width/2) - (leg_size/2)
        leg_positions = [
            (x_offset, y_offset),
            (-x_offset, y_offset),
            (x_offset, -y_offset),
            (-x_offset, -y_offset)
        ]
    
        # Create and position legs
        legs = (
            table.faces("<Z")
            .workplane()
            .pushPoints(leg_positions)
            .box(leg_size, leg_size, leg_height, centered=(True, True, False))
        )
    
        # Combine table top and legs
        final_result = table.union(legs)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00001817/gpt_generated.stl')
