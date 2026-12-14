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
        # Create the 2D shape with cutout in one chain
        result = (
            cq.Workplane("XY")
            .rect(0.75, 0.5)  # Base rectangle
            .center(0, 0.125)  # Move to position for cutout
            .rect(0.25, 0.25)  # Cutout square
            .cut()  # This won't work as expected
        )
    
        # That approach won't work either. Let me try using pushPoints:
    
        # Create base rectangle
        result = cq.Workplane("XY").rect(0.75, 0.5)
    
        # Create a separate cutout and use it
        cutout = cq.Workplane("XY").center(0, 0.125).rect(0.25, 0.25)
    
        # Try to cut using the separate shape
        result = result.cut(cutout)
    
        # Extrude
        final_result = result.extrude(0.25)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00681999/gpt_generated.stl')
