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
        plate_length = 0.231564
        plate_width = 0.028954
        plate_height = 0.926255
    
        # Hole dimensions (approximately 1/4th of plate)
        hole_length = 0.12897
        hole_width = 0.479215  # Note: This seems larger than plate width, but following prompt
    
        # Create main plate
        plate = (
            cq.Workplane("XY")
            .rect(plate_length, plate_width)
            .extrude(plate_height)
        )
    
        # Create hole (positioned at bottom with offset)
        hole_offset = 0.005463
        plate_with_hole = (
            plate.faces("<Z").workplane(offset=hole_offset)
            .rect(hole_length, hole_width)
            .cutThruAll()
        )
    
        # Final translation
        final_part = plate_with_hole.translate((-0.050509, -0.014477, 0.286873))
    
        return final_part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00684686/gpt_generated.stl')
