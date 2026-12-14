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
        # Parameters for the outer rectangle
        outer_length = 80.0
        outer_width = 50.0
        outer_height = 10.0
    
        # Parameters for the inner slot (roughly half the size)
        slot_length = 40.0
        slot_width = 25.0
        slot_depth = 6.0  # Less than outer_height to create a slot, not a through-hole
    
        # Create the outer rectangular box
        result = (
            cq.Workplane("XY")
            .rect(outer_length, outer_width)
            .extrude(outer_height)
        )
    
        # Create the inner slot by cutting from the top face
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(slot_length, slot_width)
            .cutBlind(slot_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997580/gpt_generated.stl')
