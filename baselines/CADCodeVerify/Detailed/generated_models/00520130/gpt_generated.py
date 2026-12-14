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
        # Main rectangle parameters
        main_length = 1.05
        main_width = 0.375
        main_height = 0.9
    
        # Groove rectangle parameters
        groove_length = 0.6
        groove_width = 0.15
        groove_height = 0.9
    
        # Start with the main rectangle, centered at origin
        result = cq.Workplane("XY").box(main_length, main_width, main_height, centered=True)
    
        # Left side: face at minimum X
        left_face = result.faces("<X").workplane(centerOption="CenterOfMass")
        left_groove = (
            left_face
            .center(0, 0)  # Centered on face
            .rect(groove_width, groove_length, centered=True)  # Note: width along Y, length along Z
            .extrude(-groove_width/2, both=True)  # Create a thin rectangle, but we want to extrude outwards
        )
        # Actually, we want to extrude the groove rectangle outwards from the side face, not symmetrically.
        # So, instead, extrude in -X direction for left, +X for right, by groove_width/2 (since the face is at the side).
        # But the groove rectangle should be 0.6 (length, along Z) x 0.15 (width, along Y), extruded along X.
    
        # So, on the left face (<X), sketch a rectangle 0.6 (Z) x 0.15 (Y), extrude -groove_width (outwards)
        left_groove = (
            result
            .faces("<X")
            .workplane(centerOption="CenterOfMass")
            .rect(groove_length, groove_width, centered=True)
            .extrude(-groove_width)
        )
    
        # Right side: face at maximum X
        right_groove = (
            result
            .faces(">X")
            .workplane(centerOption="CenterOfMass")
            .rect(groove_length, groove_width, centered=True)
            .extrude(groove_width)
        )
    
        # Combine all
        final_result = result.union(left_groove).union(right_groove)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520130/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520130/gpt_generated.step')
