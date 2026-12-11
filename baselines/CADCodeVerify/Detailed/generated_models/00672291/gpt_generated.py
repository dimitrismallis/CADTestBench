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
        # Dimensions (in units)
        main_length = 0.75
        main_height = 0.3
        main_width = 0.015
        ext_width = 0.15
        ext_height = main_width  # 0.015
    
        # Define the L-shape profile as a list of (x, y) points
        # Start at (0,0), bottom left corner
        points = [
            (0, 0),  # bottom left
            (0, main_height),  # up left side
            (ext_width, main_height),  # right along top extension
            (ext_width, main_height - ext_height),  # down extension height
            (main_length, main_height - ext_height),  # right along top of main body
            (main_length, 0),  # down right side
        ]
    
        # Create the L-profile and extrude
        result = (
            cq.Workplane("XY")
            .polyline(points)
            .close()
            .extrude(main_width)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00672291/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00672291/gpt_generated.step')
