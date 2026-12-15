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
        # Table top dimensions
        tabletop_length = 1.20302
        tabletop_width = 0.55872
        tabletop_height = 0.020134
    
        # Leg dimensions
        leg_size = 0.060403  # square cross-section
        leg_height = 0.75
    
        # Table top is centered at (0,0,0)
        tabletop = cq.Workplane("XY").box(tabletop_length, tabletop_width, tabletop_height, centered=True)
    
        # Calculate leg positions (outer faces flush with tabletop edges)
        x_offset = (tabletop_length / 2) - (leg_size / 2)
        y_offset = (tabletop_width / 2) - (leg_size / 2)
        z_offset = -(tabletop_height / 2) - (leg_height / 2)  # legs start at bottom of tabletop
    
        # Leg positions: four corners
        leg_positions = [
            ( x_offset,  y_offset, z_offset),
            (-x_offset,  y_offset, z_offset),
            (-x_offset, -y_offset, z_offset),
            ( x_offset, -y_offset, z_offset),
        ]
    
        # Create legs and combine with tabletop
        legs = (
            cq.Workplane("XY")
            .pushPoints([(x, y) for x, y, z in leg_positions])
            .box(leg_size, leg_size, leg_height, centered=True)
            .translate((0, 0, z_offset))
        )
    
        # Combine tabletop and legs
        table = tabletop.union(legs)
    
        return table
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00001817/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00001817/gpt_generated.step')
