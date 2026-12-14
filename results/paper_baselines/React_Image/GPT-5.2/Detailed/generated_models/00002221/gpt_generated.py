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
        # Dimensions (as given)
        L = 0.0625   # length (elongated edge)
        W = 0.75     # width
        H = 0.0034   # thickness/height of each extruded rectangle
    
        # Plate 1: "floor" on XY, thickness in +Z
        floor = (
            cq.Workplane("XY")
            # Put one long edge on the X axis at y=0, so the shared edge is easy to align
            .center(L/2, W/2)
            .rect(L, W)
            .extrude(H)
        )
    
        # Plate 2: "wall" on XZ, thickness in +Y
        # Same long edge on X axis at z=0 so it meets the floor along that edge.
        wall = (
            cq.Workplane("XZ")
            .center(L/2, W/2)
            .rect(L, W)
            .extrude(H)  # extrudes normal to XZ => +Y
        )
    
        result = floor.union(wall)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00002221/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00002221/gpt_generated.step')
