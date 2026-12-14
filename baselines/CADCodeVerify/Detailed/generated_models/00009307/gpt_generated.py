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
        # Tabletop dimensions
        table_length = 1.5
        table_width = 0.32143
        table_height = 0.064286
    
        # Leg dimensions
        leg_length = 0.064286
        leg_width = 0.32143
        leg_height = 0.47129
    
        # Calculate leg positions: 1/3 from each end along X
        leg_offset_x = (table_length / 2) - (table_length / 3)
        # Legs are centered in Y, and their top is flush with the bottom of the tabletop
        leg_z = -(table_height / 2) - (leg_height / 2)
    
        # Tabletop (centered at origin)
        tabletop = cq.Workplane("XY").box(table_length, table_width, table_height)
    
        # Left leg
        left_leg = (
            cq.Workplane("XY")
            .box(leg_length, leg_width, leg_height)
            .translate((-leg_offset_x, 0, leg_z))
        )
    
        # Right leg
        right_leg = (
            cq.Workplane("XY")
            .box(leg_length, leg_width, leg_height)
            .translate((leg_offset_x, 0, leg_z))
        )
    
        # Combine all parts
        result = tabletop.union(left_leg).union(right_leg)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00009307/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00009307/gpt_generated.step')
