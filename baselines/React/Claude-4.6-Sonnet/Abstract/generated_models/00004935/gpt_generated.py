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
        big_radius = 30       # radius of the big circle
        big_height = 20       # height of the big extruded circle
        small_radius = 22     # radius of the smaller circle (slightly smaller)
        small_height = 15     # height of the smaller extruded circle
    
        # Create the big extruded circle (cylinder)
        result = (
            cq.Workplane("XY")
            .circle(big_radius)
            .extrude(big_height)
            # Move to the top face of the big cylinder
            .faces(">Z")
            .workplane()
            # Create the slightly smaller circle on top and extrude it
            .circle(small_radius)
            .extrude(small_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00004935/gpt_generated.stl')
