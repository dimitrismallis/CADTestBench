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
        length = 100
        width = 20
        height = 20
        groove_radius = width / 2  # semi-circle matches the width
    
        # Create the rectangular prism
        base = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # Create the semi-circular profile on the YZ plane at one end of the box
        # The profile will be a half-circle (arc) from (-groove_radius, 0) to (groove_radius, 0), centered at (0, 0)
        profile = (
            cq.Workplane("YZ")
            .center(0, height/2)  # move to the top edge of the box
            .moveTo(-groove_radius, 0)
            .radiusArc((groove_radius, 0), -groove_radius)
            .close()
        )
    
        # Sweep path: along the X axis, centered at the top of the box
        path = (
            cq.Workplane("XY")
            .center(0, width/2)
            .moveTo(-length/2, height/2)
            .line(length, 0)
        )
    
        # Sweep the profile along the path to create the groove solid
        groove = profile.sweep(path, isFrenet=True)
    
        # Subtract the groove from the base
        result = base.cut(groove)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00006892/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00006892/gpt_generated.step')
