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
        diameter = 0.374906
        height = 0.1875
    
        r = diameter / 2.0
        cx = diameter / 2.0
        cy = diameter * 2.0 - 0.187124
    
        pts = [
            (0.0, 0.0),
            (0.0, diameter),
            ((diameter * 0.7) + 0.01883 - 0.0001, diameter),
        ]
    
        # Create wires and faces
        circle_wire = cq.Workplane("XY").center(cx, cy).circle(r).wire().val()
        poly_wire = cq.Workplane("XY").polyline(pts).close().wire().val()
    
        circle_face = cq.Face.makeFromWires(circle_wire)
        poly_face = cq.Face.makeFromWires(poly_wire)
    
        fused = circle_face.fuse(poly_face)
    
        # Extract faces robustly (fuse may return Face or Compound)
        if isinstance(fused, cq.Face):
            faces = [fused]
        else:
            # Compound or other shape: gather all faces inside
            faces = fused.Faces()
    
        # Extrude each face and union into one solid
        solids = [cq.Solid.extrudeLinear(f, cq.Vector(0, 0, 1), height) for f in faces]
        solid = solids[0]
        for s in solids[1:]:
            solid = solid.fuse(s)
    
        result = cq.Workplane("XY").newObject([solid])
    
        # Center vertically about Z=0
        result = result.translate((0, 0, -height / 2.0))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00857821/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00857821/gpt_generated.step')
