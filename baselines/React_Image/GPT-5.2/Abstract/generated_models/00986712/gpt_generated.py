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
        # Parameters
        L = 80.0          # overall length in X
        W = 30.0          # overall width in Y (long edges run along X)
        T = 8.0           # thickness in Z
    
        fillet_r = 6.0
    
        hole_d = 4.0
        hole_edge_offset_y = 6.0        # distance from +Y edge toward interior
        hole_offset_x_from_end = 10.0   # distance from each end along X
    
        # Create a simple plate first
        plate = cq.Workplane("XY").box(L, W, T, centered=(True, True, False))
    
        # Round ONLY the two corners that lie on the same long edge (+Y edge),
        # by filleting the two top edges that run in X at y=+W/2.
        plate = (
            plate
            .faces(">Z")
            .edges("|X")
            .edges(">Y")
            .fillet(fillet_r)
        )
    
        # Holes on the top face, close to the rounded corners, evenly spaced (symmetric)
        hole_pts = [
            (-L / 2 + hole_offset_x_from_end,  W / 2 - hole_edge_offset_y),
            ( L / 2 - hole_offset_x_from_end,  W / 2 - hole_edge_offset_y),
        ]
    
        plate = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)
        )
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00986712/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00986712/gpt_generated.step')
