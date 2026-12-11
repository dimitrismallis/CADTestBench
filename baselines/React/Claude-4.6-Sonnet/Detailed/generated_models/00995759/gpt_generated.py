import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        length = 0.75   # X
        width  = 0.5    # Y
        height = 0.375  # Z
    
        semi_diameter = 0.5357
        semi_radius   = semi_diameter / 2.0  # ~0.26785
    
        # Create the base rectangular box centered at origin
        box = cq.Workplane("XY").box(length, width, height)
    
        # Select the front face (>Y face) to place the semi-circle cutout
        # On this workplane, local X = box X, local Y = box Z
        # The semi-circle: flat edge along local Y=0 (the face surface),
        # arc bulging in local +Y direction
        # moveTo start point, arc through top, end at other side, close() draws flat edge
    
        result = (
            box
            .faces(">Y")
            .workplane(centerOption="CenterOfMass")
            .moveTo(-semi_radius, 0)
            .threePointArc((0, semi_radius), (semi_radius, 0))
            .close()
            .cutBlind(-width)  # cut through the full width inward
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00995759/gpt_generated.stl')
