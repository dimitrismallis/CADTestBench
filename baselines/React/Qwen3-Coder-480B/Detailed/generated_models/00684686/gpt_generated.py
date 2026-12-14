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
        plate_length = 0.231564
        plate_width = 0.028954
        plate_height = 0.926255
    
        # Hole dimensions 
        hole_length = 0.12897
        hole_width = plate_width / 4  # 1/4th of plate width
        hole_bottom_offset = 0.005463
        hole_depth = min(0.479215, plate_height)  # Don't cut deeper than the plate
    
        # Translation values
        translate_x = -0.050509
        translate_y = -0.014477
        translate_z = 0.286873
    
        # Create the base plate
        plate = cq.Workplane("XY").box(plate_length, plate_width, plate_height, centered=(True, True, False))
    
        # Select bottom face and create workplane
        # Position the hole in the center along X, and with offset from bottom along Y
        result = (plate.faces("<Z")
                  .workplane()
                  .center(0, -plate_width/2 + hole_width/2 + hole_bottom_offset)  # Position with offset from bottom
                  .rect(hole_length, hole_width)
                  .cutBlind(hole_depth))
    
        # Apply translation
        result = result.translate((translate_x, translate_y, translate_z))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00684686/gpt_generated.stl')
