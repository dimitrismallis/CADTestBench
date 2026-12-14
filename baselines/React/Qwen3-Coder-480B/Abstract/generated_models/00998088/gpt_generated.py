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
        # Define parameters
        plate_length = 100.0  # Longer dimension
        plate_width = 50.0    # Shorter dimension
        plate_height = 5.0    # Extrusion height
    
        # Create the base rectangular plate
        plate = cq.Workplane("XY").box(plate_length, plate_width, plate_height, centered=(True, True, False))
    
        # Define parameters for the cutout squares
        square_size = 15.0
        fillet_radius = 3.0
    
        # Create a sketch for the square cutout with rounded corners
        cutout_sketch = (
            cq.Sketch()
            .rect(square_size, square_size)
            .vertices()
            .fillet(fillet_radius)
        )
    
        # Create both cutouts using pushPoints to position them at the corners
        cutouts = (
            cq.Workplane("XY", origin=(0, 0, 0))
            .pushPoints([
                (plate_length/2 - square_size/2, plate_width/2 - square_size/2),  # Top-right corner
                (-plate_length/2 + square_size/2, plate_width/2 - square_size/2)  # Top-left corner
            ])
            .placeSketch(cutout_sketch)
            .extrude(plate_height)
        )
    
        # Cut both squares through the plate
        final_plate = plate.cut(cutouts)
    
        return final_plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00998088/gpt_generated.stl')
