import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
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
    
        # Create table top
        table = cq.Workplane("XY").box(table_length, table_width, table_height)
    
        # Calculate leg positions (1/3 from each end)
        leg_offset = table_length/3 - leg_length/2  # Distance from table edge to leg center
        left_leg_x = -table_length/2 + leg_offset
        right_leg_x = table_length/2 - leg_offset
    
        # Create left leg
        left_leg = (cq.Workplane("XY")
                    .transformed(offset=(left_leg_x, 0, -leg_height/2 - table_height/2))
                    .box(leg_length, leg_width, leg_height))
    
        # Create right leg
        right_leg = (cq.Workplane("XY")
                     .transformed(offset=(right_leg_x, 0, -leg_height/2 - table_height/2))
                     .box(leg_length, leg_width, leg_height))
    
        # Combine all parts
        desk = table.union(left_leg).union(right_leg)
    
        return desk
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00009307/gpt_generated.stl')
