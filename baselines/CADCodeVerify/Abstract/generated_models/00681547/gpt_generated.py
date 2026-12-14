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
        # Parameters for the tile
        width = 40
        height = 30
        cut = 10   # amount to cut off each top corner
        thickness = 4
    
        # Define the 6 points of the irregular hexagon (starting from bottom left, CCW)
        pts = [
            (0, 0),                          # bottom left
            (width, 0),                      # bottom right
            (width, height - cut),           # right top before cut
            (width - cut, height),           # right cut corner
            (cut, height),                   # left cut corner
            (0, height - cut),               # left top before cut
        ]
    
        # Create the sketch and extrude
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(thickness)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00681547/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00681547/gpt_generated.step')
