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
        length = 0.75
        width = 0.75
        height = 0.1875
        leg_thickness = 0.25  # Assumed thickness of the "L" legs
    
        # Define the "L" shape as a closed polyline
        pts = [
            (0, 0),
            (length, 0),
            (length, leg_thickness),
            (leg_thickness, leg_thickness),
            (leg_thickness, width),
            (0, width),
            (0, 0)
        ]
    
        # Create the "L" profile and extrude
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(height)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520150/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520150/gpt_generated.step')
