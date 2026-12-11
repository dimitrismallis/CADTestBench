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
        # Plate dimensions
        plate_length = 80
        plate_width = 40
        plate_thickness = 5
    
        # Hole dimensions (1/4th the size of the plate)
        hole_length = plate_length / 4
        hole_width = plate_width / 4
    
        # Offset from bottom edge (small gap)
        bottom_gap = 4  # mm
    
        # Create the plate
        plate = (
            cq.Workplane("XY")
            .rect(plate_length, plate_width)
            .extrude(plate_thickness)
        )
    
        # Cut the rectangular hole through the plate, near the bottom edge
        # Place the hole so its bottom edge is 'bottom_gap' above the plate's bottom edge
        hole_center_y = (-plate_width / 2) + bottom_gap + (hole_width / 2)
        hole_center_x = 0  # Centered along X
    
        result = (
            plate
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(hole_center_x, hole_center_y)
            .rect(hole_length, hole_width)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00684686/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00684686/gpt_generated.step')
