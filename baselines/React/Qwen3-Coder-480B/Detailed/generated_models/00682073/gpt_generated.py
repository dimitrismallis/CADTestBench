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
        # Create base rectangular block: 0.75 x 0.5 x 0.75
        base = cq.Workplane("XY").box(0.75, 0.5, 0.75)
    
        # Select top face and create workplane
        cutout = (
            base
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .rect(0.25, 0.5)  # Create rectangle for cutout: 0.25 x 0.5
            .cutBlind(-0.25)  # Cut down 0.25 units (negative because we're cutting down)
        )
    
        return cutout
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00682073/gpt_generated.stl')
