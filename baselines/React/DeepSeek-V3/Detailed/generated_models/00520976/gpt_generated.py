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
        # Dimensions
        base_size = 0.75
        cutout_size = 0.15
        base_height = 0.25
        cut_depth = 0.5
    
        # Calculate offset to align corners (half the difference in sizes)
        offset = (base_size - cutout_size)/2
    
        # Create base square and extrude
        base = (
            cq.Workplane("XY")
            .rect(base_size, base_size)
            .extrude(base_height)
        )
    
        # Create cutout at top-right corner
        result = (
            base.faces(">Z").workplane()
            .move(offset, offset)  # Precise positioning
            .rect(cutout_size, cutout_size)
            .cutBlind(-cut_depth)  # Cut downward through the base
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00520976/gpt_generated.stl')
