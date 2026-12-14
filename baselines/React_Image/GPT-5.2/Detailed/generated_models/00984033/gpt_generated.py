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
        # Plate dimensions: length=X, height=Y (in-plane), thickness=Z
        L = 1.5
        Y = 0.546823
        T = 0.017559
    
        hole_d = 0.301003
        r = hole_d / 2.0
    
        # Given offsets interpreted as clearance from edges to hole perimeter
        edge_clear_x = 0.446488   # from left edge to hole center? prompt says center; keep as center in X
        edge_clear_y = 0.050167   # from top edge; treat as clearance to perimeter to keep hole inside
    
        extra_spacing = 0.050167
        pitch = hole_d + extra_spacing
    
        plate = cq.Workplane("XY").box(L, Y, T, centered=True)
    
        # X per prompt: center is edge_clear_x from left edge
        x1 = -L/2 + edge_clear_x
    
        # Y adjusted to ensure full circle inside: top edge minus (clearance + radius)
        y0 = Y/2 - (edge_clear_y + r)
    
        pts = [(x1 + i * pitch, y0) for i in range(3)]
    
        result = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .hole(hole_d)
            .rotate((0, 0, 0), (0, 0, 1), 180)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00984033/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00984033/gpt_generated.step')
