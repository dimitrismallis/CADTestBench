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
        length = 1.23418
        width = 0.617188  # half the length
        height = 0.75
    
        cylinder_height = 0.140625
        cylinder_diameter = 0.380469  # quarter of the size of the prism
        padding = 0.118359
    
        # Create the main rectangular prism
        result = cq.Workplane("XY").box(length, width, height)
    
        # Calculate cylinder positions
        # Distance from center to each cylinder center
        offset_from_center = (length - 2 * padding) / 2
    
        # Add the two cylinders at the bottom face of the prism
        result = (
            result
            .faces("<Z")  # Select bottom face
            .workplane()
            .pushPoints([(-offset_from_center, 0), (offset_from_center, 0)])  # Positions for cylinders
            .circle(cylinder_diameter/2)
            .extrude(cylinder_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00520321/gpt_generated.stl')
