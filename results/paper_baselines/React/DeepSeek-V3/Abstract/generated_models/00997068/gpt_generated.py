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
        # Main rectangle dimensions
        main_length = 100  # Long rectangle
        main_width = 20
        extrude_height = 5
    
        # Create main rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(main_length, main_width)
            .extrude(extrude_height)
        )
    
        # Create cutout (1/4th length of main rectangle)
        cutout_length = main_length / 4
        cutout_width = main_width / 2
    
        # Position cutout in bottom right corner with margin
        margin = 2  # Space from edges
        cutout_x = main_length/2 - cutout_length/2 - margin  # Right side with margin
        cutout_y = -main_width/2 + cutout_width/2 + margin  # Bottom side with margin
    
        # Add cutout with filleted edges
        result = (
            result.faces(">Z").workplane()
            .transformed(offset=(cutout_x, cutout_y, 0))
            .rect(cutout_length, cutout_width)
            .cutBlind(-extrude_height)  # Cut through entire height
            .edges("|Z").fillet(1)  # Fillet vertical edges of cutout
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997068/gpt_generated.stl')
