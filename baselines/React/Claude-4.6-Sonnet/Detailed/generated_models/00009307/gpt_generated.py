import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        table_length = 1.5
        table_width = 0.32143
        table_height = 0.064286
    
        leg_length = 0.064286  # along X axis (table length direction)
        leg_width = 0.32143    # along Y axis (table width direction)
        leg_height = 0.47129   # along Z axis
    
        # The tabletop sits on top of the legs
        # Legs go from z=0 to z=leg_height
        # Tabletop goes from z=leg_height to z=leg_height + table_height
    
        # Leg positions: ~1/3 of table length from each end
        # Table extends from x = -0.75 to x = 0.75
        # 1/3 of 1.5 = 0.5
        # Left leg center: x = -0.75 + 0.5 = -0.25
        # Right leg center: x = 0.75 - 0.5 = 0.25
    
        left_leg_x = -table_length/2 + table_length/3
        right_leg_x = table_length/2 - table_length/3
    
        # Create the tabletop (centered at x=0, y=0, z = leg_height + table_height/2)
        tabletop_z_center = leg_height + table_height / 2
    
        tabletop = (
            cq.Workplane("XY")
            .box(table_length, table_width, table_height, centered=(True, True, True))
            .translate((0, 0, tabletop_z_center))
        )
    
        # Create left leg
        left_leg = (
            cq.Workplane("XY")
            .box(leg_length, leg_width, leg_height, centered=(True, True, True))
            .translate((left_leg_x, 0, leg_height / 2))
        )
    
        # Create right leg
        right_leg = (
            cq.Workplane("XY")
            .box(leg_length, leg_width, leg_height, centered=(True, True, True))
            .translate((right_leg_x, 0, leg_height / 2))
        )
    
        # Combine all parts
        desk = tabletop.union(left_leg).union(right_leg)
    
        return desk
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00009307/gpt_generated.stl')
