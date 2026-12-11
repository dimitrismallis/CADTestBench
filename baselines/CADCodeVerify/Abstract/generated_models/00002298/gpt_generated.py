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
        base_length = 60
        base_height = 30
        base_thickness = 2
    
        cutout_length = 20
        cutout_height = 10
        cutout_offset_y = 4  # how much above the midpoint of height
    
        # Create base rectangle
        result = (
            cq.Workplane("XY")
            .rect(base_length, base_height)
            .extrude(base_thickness)
        )
    
        # Position for cut-out: center in X, slightly above center in Y
        cutout_center_x = 0
        cutout_center_y = cutout_offset_y
    
        # Make the cut-out
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(cutout_center_x, cutout_center_y)
            .rect(cutout_length, cutout_height)
            .cutBlind(-base_thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00002298/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00002298/gpt_generated.step')
