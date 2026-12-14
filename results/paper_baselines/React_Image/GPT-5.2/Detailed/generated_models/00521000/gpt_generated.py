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
        # Parameters (units as given)
        height = 0.010714
        od = 1.5
        id_subtract = 0.342858  # 0.171429*2
        id_ = od - id_subtract
    
        hole_d = 0.105429
    
        # Radii
        ro = od / 2.0
        ri = id_ / 2.0
    
        # Hole centers radius: (od/2 - (od - id)/4)
        hole_r = ro - (od - id_) / 4.0
    
        # Base ring (annulus)
        ring = (
            cq.Workplane("XY")
            .circle(ro)
            .circle(ri)
            .extrude(height)
        )
    
        # Three holes in triangular (120°) pattern
        pts = []
        for ang_deg in (0, 120, 240):
            a = math.radians(ang_deg)
            pts.append((hole_r * math.cos(a), hole_r * math.sin(a)))
    
        ring_with_holes = (
            ring
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .hole(hole_d)  # through-hole (through the ring thickness)
        )
    
        # Rotate -90 degrees about Z axis
        final_result = ring_with_holes.rotate((0, 0, 0), (0, 0, 1), -90)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521000/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521000/gpt_generated.step')
