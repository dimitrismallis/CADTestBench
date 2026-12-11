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
        rect_w = 40
        rect_h = 20
        thickness = 2
    
        # Hole size (1/8th of original rectangle)
        hole_w = rect_w / 8
        hole_h = rect_h / 8
    
        # Position: centered horizontally, close to bottom (say, 2mm from bottom edge)
        hole_y = -rect_h/2 + hole_h/2 + 2  # Y coordinate for center of hole
    
        # Create base rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(rect_w, rect_h)
            .extrude(thickness)
        )
    
        # Cut the rectangular hole
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(0, hole_y)
            .rect(hole_w, hole_h)
            .cutBlind(-thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00521025/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00521025/gpt_generated.step')
