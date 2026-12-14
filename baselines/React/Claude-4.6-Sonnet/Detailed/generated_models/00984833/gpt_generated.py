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
        length = 0.475652
        width_narrow = 0.049547
        width_wide = 0.198188
        height = 0.317101
    
        # Create the bottom (wider) rectangle box
        bottom = (
            cq.Workplane("XY")
            .rect(length, width_wide)
            .extrude(height)
        )
    
        # Create the top (narrower) rectangle box, placed on top of the bottom
        top = (
            cq.Workplane("XY")
            .workplane(offset=height)
            .rect(length, width_narrow)
            .extrude(height)
        )
    
        # Combine both into a single object
        result = bottom.union(top)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00984833/gpt_generated.stl')
