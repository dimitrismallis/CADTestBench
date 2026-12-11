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
        length = 0.333015
        width = 0.908225
        height = 0.006055
        cutout_size = 0.090822
    
        # Create the main rectangular solid
        result = cq.Workplane("XY").box(length, width, height)
    
        # Calculate the positions for the corner cutouts
        # The cutouts need to be positioned so their centers are at the corners
        x_offset = (length - cutout_size) / 2
        y_offset = (width - cutout_size) / 2
    
        # Create a workplane on the top face for cutting
        # Push points at the four corners and create cutouts
        result = (
            result
            .faces(">Z")  # Select the top face
            .workplane()  # Create workplane on top face
            .pushPoints([
                (x_offset, y_offset),      # Top-right corner
                (-x_offset, y_offset),     # Top-left corner
                (x_offset, -y_offset),     # Bottom-right corner
                (-x_offset, -y_offset)     # Bottom-left corner
            ])
            .rect(cutout_size, cutout_size)
            .cutBlind(-height)  # Cut through the full height
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670274/gpt_generated.stl')
