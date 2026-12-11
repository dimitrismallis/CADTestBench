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
        # Given dimensions (units as provided in prompt)
        rect_len = 0.120604   # long direction
        rect_w   = 0.051687   # short edge that trapezium base attaches to
    
        height = 0.75
    
        # Trapezium parameters (not fully specified in prompt; choose reasonable values)
        # Base equals rectangle short edge (rect_w). Make it an isosceles trapezium extending outward.
        trap_base = rect_w
        trap_top = trap_base * 0.60     # narrower top to ensure trapezium shape
        trap_depth = rect_len * 0.35    # how far it extends from the rectangle
    
        # Coordinate convention:
        # - Rectangle spans X: [0, rect_len], Y: [-rect_w/2, +rect_w/2]
        # - Trapezium attaches to the rectangle's short edge at X=rect_len and extends to +X
        yb = trap_base / 2.0
        yt = trap_top / 2.0
    
        profile = (
            cq.Workplane("XY")
            # Rectangle wire
            .moveTo(0, -rect_w/2).lineTo(rect_len, -rect_w/2)
            .lineTo(rect_len,  rect_w/2).lineTo(0,  rect_w/2)
            .close()
            # Trapezium wire (base coincident with rectangle edge at X=rect_len)
            .moveTo(rect_len, -yb)
            .lineTo(rect_len + trap_depth, -yt)
            .lineTo(rect_len + trap_depth,  yt)
            .lineTo(rect_len,  yb)
            .close()
            # Make a single face from the two closed wires (they touch along the base)
            .combine()
            # Extrude to 3D
            .extrude(height)
        )
    
        return profile
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670457/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670457/gpt_generated.step')
