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
        # Plate parameters
        plate_length = 80.0
        plate_width = 40.0
        plate_thickness = 5.0
    
        # Hole parameters
        hole_diameter = 4.0
        hole_offset_x = 15.0  # offset from center along X axis
        hole_offset_y = 0.0   # on centerline along Y axis
    
        # Create the plate by sketching a rectangle and extruding
        plate = (
            cq.Workplane("XY")
            .rect(plate_length, plate_width)
            .extrude(plate_thickness)
        )
    
        # Cut two symmetric holes, parallel and offset from centerline
        plate_with_holes = (
            plate
            .faces(">Z").workplane()
            .pushPoints([
                (hole_offset_x, hole_offset_y),
                (-hole_offset_x, hole_offset_y)
            ])
            .hole(hole_diameter)
        )
    
        return plate_with_holes
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00033093/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00033093/gpt_generated.step')
