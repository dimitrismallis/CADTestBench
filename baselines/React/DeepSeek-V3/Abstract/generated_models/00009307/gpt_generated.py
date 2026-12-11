import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Table dimensions
        table_length = 100
        table_width = 60
        table_height = 3  # 3cm thick table top
    
        # Leg dimensions
        leg_length = table_length / 3
        leg_width = 15  # 15mm thick legs
        leg_height = 70  # 70cm tall legs
        inset = 5  # 5mm inset from table edge
    
        # Create table top
        table = cq.Workplane("XY").box(table_length, table_width, table_height)
    
        # Create left leg (positioned inset from edge)
        left_leg = (cq.Workplane("XY")
                    .transformed(offset=(-table_length/2 + leg_length/2 + inset, 0, -table_height/2 - leg_height/2))
                    .box(leg_length, leg_width, leg_height)
                    .edges("|Z").fillet(2))  # Add 2mm fillet to vertical edges
    
        # Create right leg (positioned inset from edge)
        right_leg = (cq.Workplane("XY")
                     .transformed(offset=(table_length/2 - leg_length/2 - inset, 0, -table_height/2 - leg_height/2))
                     .box(leg_length, leg_width, leg_height)
                     .edges("|Z").fillet(2))  # Add 2mm fillet to vertical edges
    
        # Combine all parts
        desk = table.union(left_leg).union(right_leg)
    
        return desk
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00009307/gpt_generated.stl')
