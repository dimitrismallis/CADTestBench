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
        # Parameters
        tabletop_length = 80
        tabletop_width = 40
        tabletop_thickness = 4
    
        leg_length = 10
        leg_width = 20
        leg_height = 20
    
        # Create tabletop
        tabletop = (
            cq.Workplane("XY")
            .rect(tabletop_length, tabletop_width)
            .extrude(tabletop_thickness)
        )
    
        # Calculate leg positions (centered on Y, at each end in X)
        leg_offset_x = (tabletop_length / 2) - (leg_length / 2)
        leg_offset_y = 0  # centered in Y
    
        # Add two legs on top face
        legs = (
            cq.Workplane("XY")
            .workplane(offset=tabletop_thickness)
            .pushPoints([
                ( leg_offset_x, leg_offset_y),
                (-leg_offset_x, leg_offset_y)
            ])
            .rect(leg_length, leg_width)
            .extrude(leg_height)
        )
    
        # Combine tabletop and legs
        result = tabletop.union(legs)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997677/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997677/gpt_generated.step')
