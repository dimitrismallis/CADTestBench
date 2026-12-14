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
        # Define dimensions
        length = 50.0
        width = 30.0
        base_height = 10.0
        slot_depth = 6.0
    
        # Create the main rectangular body
        base_rect = cq.Workplane("XY").rect(length, width).extrude(base_height)
    
        # Create a smaller rectangle for the slot (half the size)
        slot_length = length / 2
        slot_width = width / 2
    
        # Cut the slot by extruding the smaller rectangle negatively
        result = base_rect.faces(">Z").workplane().rect(slot_length, slot_width).cutBlind(-slot_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997580/gpt_generated.stl')
