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
        # --- Parameters ---
        length = 96.0      # long side of rectangle
        width = 16.0       # short side of rectangle
        base_thick = 6.0   # extrusion of base
    
        # Small square parameters
        sq_len = length / 16.0      # 1/16 of base length
        sq_wid = width              # same as base width
        sq_thick = base_thick / 3.0 # 1/3 of base extrusion
    
        # --- Base rectangle ---
        base = cq.Workplane("XY").rect(length, width).extrude(base_thick)
    
        # --- Small squares ---
        # Position: center of each short edge (Y = +width/2 and Y = -width/2)
        # Place squares so their bottom is flush with the base's bottom (Z=0)
        # Centered in X, so X=0
    
        # First square (at +Y)
        sq1 = (
            cq.Workplane("XY")
            .center(0, width/2 + sq_len/2)
            .rect(sq_len, sq_wid)
            .extrude(sq_thick)
        )
    
        # Second square (at -Y)
        sq2 = (
            cq.Workplane("XY")
            .center(0, -width/2 - sq_len/2)
            .rect(sq_len, sq_wid)
            .extrude(sq_thick)
        )
    
        # --- Combine all parts ---
        result = base.union(sq1).union(sq2)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672272/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672272/gpt_generated.step')
