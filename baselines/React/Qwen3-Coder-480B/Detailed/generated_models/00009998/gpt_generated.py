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
        length = 0.333333
        width = 0.066667
        height = 0.083333
        cyl_radius = 0.022222
        cyl_height = 0.666667
    
        # Create the base rectangle (extruded)
        base = cq.Workplane("XY").box(length, width, height)
    
        # Add cylinder near one edge of the top surface
        # Select top face, create workplane, move to edge position, then extrude cylinder
        result = (base
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .center(length/2 - cyl_radius, 0)  # Move near the edge (X direction)
                  .circle(cyl_radius)
                  .extrude(cyl_height))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00009998/gpt_generated.stl')
