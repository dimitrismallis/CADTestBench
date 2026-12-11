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
        d = 0.375
        r = d / 2.0
        h = 0.691189
        top_chord_len = 0.208765
    
        # Base cylinder (base at Z=0)
        cyl = cq.Workplane("XY").cylinder(h, r, centered=(True, True, False))
    
        # Cutting plane definition using 3 points:
        # Bottom chord endpoints at z=0: A(-r,0,0), B(r,0,0)
        # One top point at z=h on shorter chord: C(-L/2, 0, h)
        L = min(top_chord_len, 2 * r * 0.999999)
        A = cq.Vector(-r, 0, 0)
        B = cq.Vector( r, 0, 0)
        C = cq.Vector(-L/2.0, 0, h)
    
        # Define plane through A, B, C
        # xDir along AB, normal from (AB x AC)
        xDir = (B - A).normalized()
        normal = (B - A).cross(C - A).normalized()
        cut_plane = cq.Plane(origin=A, xDir=xDir, normal=normal)
    
        # Create a huge box on that plane so that one face coincides with the cutting plane.
        # Then shift it slightly along plane normal so it removes one side.
        big = 10 * d
        cutter = (
            cq.Workplane(cut_plane)
            .box(big, big, big, centered=(False, True, True))  # starts at plane, extends +Xdir
        )
    
        # Nudge cutter across the plane so it definitely intersects cylinder volume
        cutter = cutter.translate((normal.x * 0.001, normal.y * 0.001, normal.z * 0.001))
    
        sliced = cyl.cut(cutter)
    
        # Rotate for presentation
        final_result = sliced.rotate((0, 0, 0), (0, 0, 1), 30)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00036518/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00036518/gpt_generated.step')
