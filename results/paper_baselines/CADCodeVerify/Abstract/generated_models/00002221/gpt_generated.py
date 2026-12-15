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
        length = 40   # length of each rectangle
        width = 4     # thickness of each rectangle
        height = 20   # extrusion height of each rectangle
    
        # "Floor" rectangle: lies flat on XY, extruded in Z
        floor = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))
    
        # "Wall" rectangle: stands up in YZ, extruded in X, positioned to share edge with floor
        # To do this, create on YZ, extrude in X, then move so its bottom edge is at Z=height (top of floor)
        wall = (
            cq.Workplane("YZ")
            .box(length, width, height, centered=(True, True, False))
            .translate((0, 0, height))  # move up so bottom of wall sits on top of floor
        )
    
        # Combine both
        result = floor.union(wall)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00002221/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00002221/gpt_generated.step')
