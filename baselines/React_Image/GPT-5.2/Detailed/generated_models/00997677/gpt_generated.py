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
        # Parameters (units as given)
        base_L = 1.5
        base_W = 0.75
        base_T = 0.034954
    
        col_L = 0.35911
        col_W = 0.581568
        col_H = 0.699153
    
        margin = 0.055864  # margin from the base edge along the length direction
    
        # Column center positions along X (length axis), symmetric about origin
        x_center = (base_L / 2) - margin - (col_L / 2)
        col_centers = [(-x_center, 0.0), (x_center, 0.0)]
    
        # Base
        result = cq.Workplane("XY").rect(base_L, base_W).extrude(base_T)
    
        # Columns on the top face of the base
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(col_centers)
            .rect(col_L, col_W)
            .extrude(col_H)
        )
    
        # Translate so column bases align with the bottom of the base rectangle
        # (columns were built starting at z=base_T; shifting down by base_T makes their bases at z=0,
        # matching the bottom of the base after the same shift)
        result = result.translate((0, 0, -base_T))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997677/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997677/gpt_generated.step')
