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
        plate_length = 100
        plate_width = 60
        plate_thickness = 5
        hole_diameter = 8
        hole_spacing = 18  # center-to-center spacing
        hole_offset_x = 12  # distance from left edge to first hole center
        hole_offset_y = 12  # distance from top edge to hole center
    
        # Create the plate
        plate = cq.Workplane("XY").box(plate_length, plate_width, plate_thickness, centered=(True, True, False))
    
        # Calculate Y position for holes (top left corner, so Y is positive)
        hole_y = (plate_width / 2) - hole_offset_y
    
        # X positions for the three holes
        hole_xs = [
            (-plate_length / 2) + hole_offset_x + i * hole_spacing
            for i in range(3)
        ]
    
        # Cut the holes
        result = (
            plate
            .faces(">Z").workplane()
            .pushPoints([(x, hole_y) for x in hole_xs])
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00984033/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00984033/gpt_generated.step')
