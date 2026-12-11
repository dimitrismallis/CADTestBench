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
        # L-bracket parameters
        leg_length = 20
        leg_width = 6
        thickness = 5
    
        # Define the "L" profile as a list of points
        points = [
            (0, 0),
            (leg_length, 0),
            (leg_length, leg_width),
            (leg_width, leg_width),
            (leg_width, leg_length),
            (0, leg_length),
            (0, 0)
        ]
    
        # Create the L-shaped bracket by extruding the profile
        result = (
            cq.Workplane("XY")
            .polyline(points)
            .close()
            .extrude(thickness)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00996329/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00996329/gpt_generated.step')
