import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Main dimensions
        length = 0.333015
        width = 0.908225
        height = 0.006055
    
        # Cutout dimensions
        cutout_size = 0.090822
    
        # Create main rectangle
        result = cq.Workplane("XY").box(length, width, height)
    
        # Add cutouts exactly at each corner
        result = (
            result.faces(">Z").workplane()
            .rect(length, width, forConstruction=True)  # Full size construction rectangle
            .vertices()
            .rect(cutout_size, cutout_size)
            .cutBlind(-height)  # Cut through full height
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670274/gpt_generated.stl')
