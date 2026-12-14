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
        # Define parameters
        length = 0.875
        width = 0.15
        height = 1.5
        fillet_radius = 0.05  # Keeping small to avoid conflicts
        hole_diameter = 0.3
        padding = -0.639071
    
        # Create a rectangle and extrude it
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Fillet two corners of the same long edge
        # Let's fillet the two corners on the bottom face (Z=0) along the same long edge
        # We'll fillet the corners at minimum Y (front face) at both ends (min and max X)
        result = result.faces("<Y").edges("<Z").fillet(fillet_radius)
    
        # Create holes on the same side as the rounded corners
        # The rounded corners are on the <Y face, so we'll put holes on that face too
        # Interpreting the padding instruction literally:
        # "adding a padding of approximately -0.639071 units to the length and height dimensions"
        # This is confusing since padding is negative and larger than our dimensions
        # Let's try a different interpretation - maybe it's an offset from the center
    
        # Let's place holes at positions calculated with the padding value
        # Since the padding is negative and large in magnitude, perhaps it's meant to be 
        # used as an offset from the maximum extent
    
        # A more reasonable approach - place holes near the corners with a small offset
        offset_from_corner = 0.1
    
        result = (result
                  .faces("<Y")  # Select the face with the filleted corners
                  .workplane()
                  .pushPoints([
                      (length/2 - offset_from_corner, height/2),  # Near top-right corner of face
                      (-length/2 + offset_from_corner, height/2)   # Near top-left corner of face
                  ])
                  .hole(hole_diameter))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00986712/gpt_generated.stl')
