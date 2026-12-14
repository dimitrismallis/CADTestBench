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
        length = 0.75
        width = 0.28043
        height = 0.02045
    
        cut_length = 0.318403
        cut_width = 0.157741
        cut_offset = 0.021963
    
        # Create the main rectangular prism
        part = cq.Workplane("XY").box(length, width, height)
    
        # Calculate the position for the cut-out
        # Centered along length (x-axis): x=0
        # Offset above midpoint of width (y-axis): y=cut_offset
        # At the same height (z-axis): z=0
    
        # Create the cut-out
        part = (part
                .faces(">Z")  # Select top face
                .workplane()  # Create workplane on top face
                .center(0, cut_offset)  # Position the cut-out with the specified offset
                .rect(cut_length, cut_width)  # Create the rectangle for cut
                .cutThruAll())  # Cut through the entire part
    
        # Rotate the entire part by -90 degrees around the x-axis
        part = part.rotate((0, 0, 0), (1, 0, 0), -90)
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00002298/gpt_generated.stl')
