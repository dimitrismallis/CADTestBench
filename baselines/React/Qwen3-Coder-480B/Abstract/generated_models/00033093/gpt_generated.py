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
        plate_length = 100.0
        plate_width = 50.0
        plate_height = 10.0
        hole_diameter = 8.0
        hole_offset = 15.0  # Offset from centerline
    
        # Create the base plate by sketching a rectangle and extruding
        result = (
            cq.Workplane("XY")
            .rect(plate_length, plate_width)
            .extrude(plate_height)
            # Select top face and create workplane for hole placement
            .faces(">Z")
            .workplane()
            # Create two points for hole locations, offset from center
            .pushPoints([(-hole_offset, 0), (hole_offset, 0)])
            # Cut holes
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00033093/gpt_generated.stl')
