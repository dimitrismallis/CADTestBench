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
        # Create the base rectangular object
        result = (
            cq.Workplane("XY")
            .box(0.75, 0.5, 0.375)  # length, width, height
        )
    
        # Add semi-circular cutout on the longer side (0.75 length side)
        radius = 0.5357 / 2  # Convert diameter to radius
        result = (
            result
            .faces(">Y")  # Select one of the longer sides
            .workplane()  # Create workplane on this face
            .center(0, 0)  # Center the sketch on the face
            .moveTo(-radius, 0)  # Start at left edge of semi-circle
            .threePointArc((0, radius), (radius, 0))  # Create semi-circle with exact radius
            .close()  # Close the wire (adds the straight edge along the face)
            .cutThruAll()  # Cut through the entire object
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00995759/gpt_generated.stl')
