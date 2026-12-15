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
        length = 20.0
        width = 10.0
        height = 5.0
        radius = 3.0
    
        # Create the base rectangular solid
        base = cq.Workplane("XY").box(length, width, height)
    
        # Select the front face (positive Y face) which is one of the longer sides
        workplane_on_face = base.faces(">Y").workplane(centerOption="CenterOfMass")
    
        # Draw a semi-circle on this face with the flat edge on the bottom (aligned with the rectangle edge)
        # Position it at the bottom center of the face
        # The threePointArc will create the curved part of the semi-circle
        semi_circle_cut = (
            workplane_on_face
            .center(0, -width/2)  # Position at the very bottom edge of the face
            .moveTo(-radius, 0)   # Start at left of the diameter
            .threePointArc((0, -radius), (radius, 0))  # Draw arc to right of the diameter
            .close()  # Close the shape (this connects back to the starting point)
        )
    
        # Cut the semi-circle through the entire solid
        result = semi_circle_cut.cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00995759/gpt_generated.stl')
