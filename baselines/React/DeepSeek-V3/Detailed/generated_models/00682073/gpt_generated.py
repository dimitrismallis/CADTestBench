import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create the base rectangular block
        u_shape = (
            cq.Workplane("XY")
            .rect(0.75, 0.5)  # Length 0.75, width 0.5
            .extrude(0.75)    # Height 0.75
            # Select top face and create workplane for cutout
            .faces(">Z")
            .workplane()
            # Create centered rectangle for cutout (0.25 length, 0.5 width)
            .rect(0.25, 0.5)
            # Cut all the way through to form clear U shape
            .cutThruAll()
        )
        return u_shape
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00682073/gpt_generated.stl')
