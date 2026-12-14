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
        # Main rectangle: 1.05 (X) x 0.375 (Y) x 0.9 (Z)
        main_box = cq.Workplane("XY").box(1.05, 0.375, 0.9)
    
        # Right side face (at x = +0.525), extrude outward in +X direction
        # The face normal points in +X, so extrude goes outward
        # Sketch on YZ plane: 0.6 (Z height) x 0.15 (Y width)
        right_protrusion = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(0.525, 0, 0), rotate=cq.Vector(0, -90, 0))
            .rect(0.9, 0.15)  # on the face: 0.9 in Z direction, 0.15 in Y direction
            .extrude(0.6)     # extrude 0.6 outward in +X
        )
    
        # Left side face (at x = -0.525), extrude outward in -X direction
        left_protrusion = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(-0.525, 0, 0), rotate=cq.Vector(0, 90, 0))
            .rect(0.9, 0.15)  # on the face: 0.9 in Z direction, 0.15 in Y direction
            .extrude(0.6)     # extrude 0.6 outward in -X
        )
    
        # Combine all parts
        result = main_box.union(right_protrusion).union(left_protrusion)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00520130/gpt_generated.stl')
