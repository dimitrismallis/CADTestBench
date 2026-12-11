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
        tabletop_length = 80.0
        tabletop_width = 40.0
        tabletop_thickness = 4.0
        leg_side = 4.0
        leg_height = 40.0
    
        # Create tabletop (centered at origin)
        tabletop = cq.Workplane("XY").box(tabletop_length, tabletop_width, tabletop_thickness, centered=(True, True, False))
    
        # Calculate leg positions (corners, flush with tabletop edges)
        x_offset = (tabletop_length / 2) - (leg_side / 2)
        y_offset = (tabletop_width / 2) - (leg_side / 2)
        leg_z = -leg_height  # legs extend downward from tabletop bottom
    
        leg_positions = [
            ( x_offset,  y_offset),
            (-x_offset,  y_offset),
            (-x_offset, -y_offset),
            ( x_offset, -y_offset),
        ]
    
        # Create legs and combine with tabletop
        legs = (
            cq.Workplane("XY")
            .pushPoints(leg_positions)
            .box(leg_side, leg_side, leg_height, centered=(True, True, False))
        )
    
        # Move legs to start at bottom of tabletop
        legs = legs.translate((0, 0, -leg_height))
    
        # Combine tabletop and legs
        table = tabletop.union(legs)
    
        return table
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00001817/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00001817/gpt_generated.step')
