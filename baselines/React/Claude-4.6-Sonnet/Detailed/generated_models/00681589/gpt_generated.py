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
        # Star points coordinates
        points = [
            (0, 0.07722659),
            (0.01489577, 0.03904715),
            (0.07129721, 0.03904715),
            (0.01778815, 0.01070181),
            (0.05105054, -0.0378901),
            (0, -0.0083879),
            (-0.0539429, -0.03470857),
            (-0.02183747, 0.006074),
            (-0.07071871, 0.02429601),
            (-0.01865585, 0.036444),
            (0.0, 0.0772265),
        ]
    
        extrude_height = 0.0634998086654784
        scale_factor = 9.711714302145034
    
        # Create the star shape using polyline and close
        result = (
            cq.Workplane("XY")
            .polyline(points)
            .close()
            .extrude(extrude_height)
        )
    
        # Scale the model
        # CadQuery doesn't have a direct scale method on Workplane,
        # so we use the underlying shape's scale transformation
        shape = result.val()
        scaled_shape = shape.scale(scale_factor)
    
        final_result = cq.Workplane("XY").add(scaled_shape)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00681589/gpt_generated.stl')
