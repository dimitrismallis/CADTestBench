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
        base_length = 40
        base_width = 20
        base_height = 6
    
        slot_length = base_length / 2
        slot_width = base_width / 2
        slot_depth = 3  # less than base_height
    
        # Create base rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(base_length, base_width)
            .extrude(base_height)
        )
    
        # Create slot: center, smaller rectangle, cut down into base
        result = (
            result
            .faces(">Z").workplane()
            .rect(slot_length, slot_width)
            .cutBlind(-slot_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997580/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997580/gpt_generated.step')
