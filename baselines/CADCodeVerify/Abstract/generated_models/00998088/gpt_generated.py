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
        rect_length = 80
        rect_width = 30
        rect_thickness = 4
    
        cutout_size = 12
        cutout_fillet = 2
    
        # Main plate
        plate = (
            cq.Workplane("XY")
            .sketch()
            .rect(rect_length, rect_width)
            .finalize()
            .extrude(rect_thickness)
        )
    
        # Positions for cutouts: bottom-left and bottom-right corners (long edge)
        cutout_offset_x = (rect_length / 2) - (cutout_size / 2)
        cutout_offset_y = (rect_width / 2) - (cutout_size / 2)
    
        # Create the filleted square sketch for cutout
        cutout_sketch = (
            cq.Sketch()
            .rect(cutout_size, cutout_size)
            .vertices()
            .fillet(cutout_fillet)
        )
    
        # Cutout positions (relative to plate center)
        cutout_positions = [
            (-cutout_offset_x, -cutout_offset_y),  # bottom-left
            (cutout_offset_x, -cutout_offset_y),   # bottom-right
        ]
    
        # Cut the two filleted squares from the plate
        for pos in cutout_positions:
            plate = (
                plate.faces(">Z")
                .workplane(centerOption="CenterOfMass")
                .center(pos[0], pos[1])
                .placeSketch(cutout_sketch)
                .cutBlind(-rect_thickness)
            )
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998088/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998088/gpt_generated.step')
