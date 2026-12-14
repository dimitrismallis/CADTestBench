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
        thickness = 12.0
    
        # How "close to 180°" the split should feel:
        # smaller kink_y => closer to straight line.
        kink_y = 0.9
    
        # --- 2D profile points (in XY), going counter-clockwise ---
        # This is basically a house/pentagon silhouette, but the top "ridge"
        # is made of two top edges, and each of those is split into 2 segments
        # with a very shallow kink (obtuse angle near 180°).
        pts = [
            (-40.0, -25.0),  # bottom-left
            ( 40.0, -25.0),  # bottom-right
            ( 28.0,  10.0),  # right-upper shoulder
    
            # Top-right edge split into two segments (shallow kink)
            ( 15.0,  23.0),
            (  2.0,  23.0 + kink_y),
    
            # Top-left edge split into two segments (shallow kink)
            (-12.0,  23.0),
            (-26.0,  10.0),  # left-upper shoulder
        ]
    
        profile = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
        )
    
        result = profile.extrude(thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00039777/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00039777/gpt_generated.step')
