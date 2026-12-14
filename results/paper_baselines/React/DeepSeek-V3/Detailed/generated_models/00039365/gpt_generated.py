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
        # Define parallelogram points
        points = [
            (0.6147, 0),
            (1.500795, 0),
            (0.886095, 0.354438),
            (0, 0.354438)
        ]
    
        # Create the base parallelogram and extrude
        base = (
            cq.Workplane("XY")
            .polyline(points)
            .close()
            .extrude(0.425326)
        )
    
        # Get the top face and its center of mass
        top_face = base.faces(">Z").val()
        center = top_face.Center()
    
        # Create the square cutout using the face's center
        result = (
            base.faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(0.306589, 0.25874)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00039365/gpt_generated.stl')
