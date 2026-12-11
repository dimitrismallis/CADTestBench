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
        width = 10
        length = 5 * width
        height = 5  # Arbitrary height for the box
        cylinder_radius = width / 3
    
        # Create rectangular base
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Add cylinder on top near one edge
        result = (result
                  .faces(">Z")
                  .workplane()
                  .center(-length/2 + width, 0)  # Position near left edge
                  .circle(cylinder_radius)
                  .extrude(height))  # Same height as base
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00009998/gpt_generated.stl')
