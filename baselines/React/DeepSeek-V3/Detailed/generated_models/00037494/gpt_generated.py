import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Outer dimensions
        outer_width = 0.23077
        outer_depth = 0.23077
        length = 0.75
    
        # Inner dimensions (calculated from padding)
        padding = 0.023077
        inner_width = outer_width - 2 * padding
        inner_depth = outer_depth - 2 * padding
    
        # Create the outer pipe
        pipe = (
            cq.Workplane("XZ")
            .rect(outer_width, outer_depth)
            .extrude(length)
        )
    
        # Cut the inner hole
        pipe = (
            pipe.faces(">Y")
            .workplane()
            .rect(inner_width, inner_depth)
            .cutBlind(-length)  # Negative extrusion to cut through
        )
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00037494/gpt_generated.stl')
