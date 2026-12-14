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
        # Create base box: 0.75 x 0.75 x 0.25
        base = cq.Workplane("XY").box(0.75, 0.75, 0.25, centered=False)
    
        # Select top face and position the cut correctly
        # We want the top-right corners to touch, so we need to position the 
        # small square such that its top-right corner is at (0.75, 0.75)
        # Since the square is 0.15x0.15, its center should be at (0.75-0.15/2, 0.75-0.15/2)
        result = (base
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .center(0.75 - 0.15/2, 0.75 - 0.15/2)  # Position for corner alignment
                  .rect(0.15, 0.15, forConstruction=False)  # Create 0.15x0.15 square
                  .cutBlind(-0.5)  # Cut downward 0.5 units (negative extrusion)
                 )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00520976/gpt_generated.stl')
