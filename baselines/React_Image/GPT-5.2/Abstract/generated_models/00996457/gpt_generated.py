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
        # --- Parameters ---
        R = 20.0          # radius of the two main circles
        r = 8.0           # radius of the two cutout circles
        center_dx = 14.0  # half-spacing between circle centers (overlap when < R)
        thickness = 12.0  # extrusion height
    
        c1 = (-center_dx, 0.0, 0.0)
        c2 = ( center_dx, 0.0, 0.0)
        n  = (0.0, 0.0, 1.0)
    
        # Outer 2D region: union of two equal circles
        outer_w1 = cq.Wire.makeCircle(R, c1, n)
        outer_w2 = cq.Wire.makeCircle(R, c2, n)
        outer_f = cq.Face.makeFromWires(outer_w1).fuse(cq.Face.makeFromWires(outer_w2))
    
        # Inner cut 2D region: union of two smaller circles at the same centers
        inner_w1 = cq.Wire.makeCircle(r, c1, n)
        inner_w2 = cq.Wire.makeCircle(r, c2, n)
        inner_f = cq.Face.makeFromWires(inner_w1).fuse(cq.Face.makeFromWires(inner_w2))
    
        # Subtract inner region from outer region (creates a face with holes)
        final_face = outer_f.cut(inner_f)
    
        # Extrude to 3D
        result = cq.Workplane("XY").add(final_face).extrude(thickness)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00996457/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00996457/gpt_generated.step')
