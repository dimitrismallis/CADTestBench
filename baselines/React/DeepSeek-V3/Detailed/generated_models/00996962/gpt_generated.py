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
        plate_length = 1.5
        plate_width = 1.37143  # Approximately 2/3 of length
        plate_height = 0.078171
    
        # Groove dimensions
        groove_length = 0.085714
        groove_height = plate_height
        groove_offset = 0.685714  # From left edge
    
        # Create the base plate
        plate = (
            cq.Workplane("XY")
            .rect(plate_length, plate_width)
            .extrude(plate_height)
        )
    
        # Create the groove by cutting a rectangle through the plate
        # Position the groove at the specified offset from left edge
        groove = (
            plate.faces(">Y")  # Select front face
            .workplane(centerOption="CenterOfMass")
            .transformed(offset=(-plate_length/2 + groove_offset, 0, 0))
            .rect(groove_length, groove_height)
            .cutThruAll()
        )
    
        return groove
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00996962/gpt_generated.stl')
