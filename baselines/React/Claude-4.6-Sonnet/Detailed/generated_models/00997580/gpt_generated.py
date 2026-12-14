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
        # Base dimensions
        length = 1.125
        width = 1.5
        height = 0.06
    
        # Slot dimensions
        slot_length = 0.3825
        slot_width = 0.7575
        slot_depth = 0.03
    
        # Create the base rectangular object
        base = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Create the slot on the top face (centered)
        result = (
            base
            .faces(">Z")
            .workplane()
            .rect(slot_length, slot_width)
            .cutBlind(slot_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997580/gpt_generated.stl')
