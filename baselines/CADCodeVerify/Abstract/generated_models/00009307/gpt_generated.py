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
        # Table parameters
        table_length = 120.0  # X direction
        table_width = 60.0    # Y direction
        table_thickness = 5.0 # Z direction (height of tabletop)
    
        # Leg parameters
        leg_length = table_length / 3.0
        leg_width = 8.0
        leg_thickness = table_thickness  # same as tabletop thickness
        leg_height = 60.0  # height of legs (vertical, Z direction)
    
        # Tabletop (centered at origin)
        tabletop = cq.Workplane("XY").box(table_length, table_width, table_thickness, centered=(True, True, False))
    
        # Left leg position (flush with left side, under tabletop)
        left_leg_x = -table_length/2 + leg_length/2
        left_leg_y = 0
        left_leg_z = -leg_height
        left_leg = (
            cq.Workplane("XY")
            .center(left_leg_x, left_leg_y)
            .box(leg_length, leg_width, leg_height, centered=(True, True, False))
            .translate((0, 0, left_leg_z))
        )
    
        # Right leg position (flush with right side, under tabletop)
        right_leg_x = table_length/2 - leg_length/2
        right_leg_y = 0
        right_leg_z = -leg_height
        right_leg = (
            cq.Workplane("XY")
            .center(right_leg_x, right_leg_y)
            .box(leg_length, leg_width, leg_height, centered=(True, True, False))
            .translate((0, 0, right_leg_z))
        )
    
        # Combine tabletop and legs
        result = tabletop.union(left_leg).union(right_leg)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00009307/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00009307/gpt_generated.step')
