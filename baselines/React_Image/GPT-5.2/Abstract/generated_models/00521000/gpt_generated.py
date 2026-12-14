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
        # --- Parameters (mm) ---
        outer_d = 30.0
        ring_width = 3.0          # small band width (radial thickness)
        height = 3.0              # ring thickness (Z)
        hole_d = 2.0              # must be < ring_width
        hole_bolt_r = (outer_d/2 - ring_width/2)  # centered within the band
    
        inner_d = outer_d - 2 * ring_width
        if hole_d >= ring_width:
            hole_d = ring_width * 0.6  # safeguard
    
        # --- Base ring (annulus extrude) ---
        ring = (
            cq.Workplane("XY")
            .circle(outer_d / 2)
            .circle(inner_d / 2)
            .extrude(height)
        )
    
        # --- 3 holes in triangular formation (equilateral) ---
        angles = [0, 120, 240]
        pts = [(hole_bolt_r * math.cos(math.radians(a)),
                hole_bolt_r * math.sin(math.radians(a))) for a in angles]
    
        result = (
            ring
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .hole(hole_d)  # thru all by default when depth=None
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521000/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521000/gpt_generated.step')
