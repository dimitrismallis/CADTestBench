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
        # Main plate dimensions
        plate_width = 40
        plate_length = 60
        plate_height = 5
    
        # Calculate smaller rectangle dimensions (1/4th size)
        hole_width = plate_width / 4
        hole_length = plate_length / 4
    
        # Margin from bottom edge
        margin = 5
    
        # Create the main plate with a hole
        result = (
            cq.Workplane("XY")
            # Create base plate
            .rect(plate_width, plate_length)
            .extrude(plate_height)
    
            # Create centered hole at bottom with margin
            .faces(">Z")
            .workplane()
            .transformed(offset=(0, -plate_length/2 + hole_length/2 + margin, 0))
            .rect(hole_width, hole_length)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00684686/gpt_generated.stl')
