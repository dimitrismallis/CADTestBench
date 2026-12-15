import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    from cadquery import selectors
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        L = 0.875
        W = 0.15
        H = 1.5
    
        fillet_r_req = 0.25
        hole_d = 0.3
        pad = -0.639071
    
        # Clamp fillet radius to what geometry can support
        # (must be <= half of the smaller in-plane dimension)
        fillet_r = min(fillet_r_req, 0.49 * min(L, W))
    
        # Base solid
        part = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # Fillet two vertical edges at the +Y side corners
        corner1 = (-L / 2,  W / 2, H / 2)
        corner2 = ( L / 2,  W / 2, H / 2)
    
        edge1 = part.edges("|Z").edges(selectors.NearestToPointSelector(corner1)).val()
        edge2 = part.edges("|Z").edges(selectors.NearestToPointSelector(corner2)).val()
    
        part = part.newObject([edge1, edge2]).fillet(fillet_r)
    
        # Hole placement (same side as rounded corners: +Y side)
        usable_L = L + pad
        usable_H = H + pad
    
        inset_x = max(0.02, min(L/2 - 0.01, (abs(usable_L) + abs(usable_H)) * 0.05))
        x1 = -L/2 + inset_x
        x2 =  L/2 - inset_x
    
        y_hole = W/2 - max(0.01, min(W*0.2, hole_d*0.3))
    
        part = (
            part
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(x1, y_hole), (x2, y_hole)])
            .hole(hole_d)
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00986712/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00986712/gpt_generated.step')
