import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Table parameters
        table_length = 120   # mm
        table_width = 80     # mm
        table_thickness = 10 # mm
    
        leg_size = 8         # mm (square cross-section)
        leg_height = 70      # mm
    
        # Create the tabletop (rectangle)
        tabletop = cq.Workplane("XY").box(table_length, table_width, table_thickness)
    
        # Calculate leg positions (at each corner, inset by half leg size)
        offset_x = (table_length / 2) - (leg_size / 2)
        offset_y = (table_width / 2) - (leg_size / 2)
    
        # Leg positions (four corners)
        leg_positions = [
            ( offset_x,  offset_y),
            (-offset_x,  offset_y),
            ( offset_x, -offset_y),
            (-offset_x, -offset_y),
        ]
    
        # The legs hang below the tabletop
        # Tabletop is centered at z=0, so bottom face is at z = -table_thickness/2
        # Legs extend downward from there
        leg_z_center = -(table_thickness / 2) - (leg_height / 2)
    
        # Create each leg and union with the tabletop
        result = tabletop
        for (lx, ly) in leg_positions:
            leg = (
                cq.Workplane("XY")
                .center(lx, ly)
                .box(leg_size, leg_size, leg_height, centered=True)
                .translate((0, 0, leg_z_center))
            )
            result = result.union(leg)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00001817/gpt_generated.stl')
