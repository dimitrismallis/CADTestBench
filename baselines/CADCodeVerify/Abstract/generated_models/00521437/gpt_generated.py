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
        base_width = 120.0
        base_height = 10.0
        base_thickness = 3.0
    
        # Hole parameters
        hole_width = 50.0   # slightly less than half of base_width
        hole_height = 6.0   # slightly less than base_height
        hole_offset_x = 25.0  # distance from center to hole center (symmetrical)
        hole_offset_y = 0.0   # centered vertically
    
        # Create base rectangle
        result = (
            cq.Workplane("XY")
            .rect(base_width, base_height)
            .extrude(base_thickness)
        )
    
        # Create two symmetric rectangular holes on the top face
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(-hole_offset_x, hole_offset_y), (hole_offset_x, hole_offset_y)])
            .rect(hole_width, hole_height)
            .cutBlind(-base_thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00521437/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00521437/gpt_generated.step')
