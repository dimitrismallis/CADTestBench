import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        base_size = 1.5
        height = 0.023438
        margin = 0.05625
        small_size = base_size - 2 * margin  # 1.3875
    
        # Create the bottom square extrusion
        bottom = (
            cq.Workplane("XY")
            .rect(base_size, base_size)
            .extrude(height)
        )
    
        # Create the top square extrusion (smaller, placed on top)
        top = (
            cq.Workplane("XY")
            .workplane(offset=height)
            .rect(small_size, small_size)
            .extrude(height)
        )
    
        # Combine both
        result = bottom.union(top)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00676218/gpt_generated.stl')
