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
        # Dimensions (units as provided)
        bottom_len = 0.495408
        top_len    = 0.148743
        trap_h     = 0.233091
        width_z    = 0.744939  # extrusion distance along +Z
    
        # Centered isosceles trapezoid in XY:
        # bottom edge at y = -h/2, top edge at y = +h/2
        b = bottom_len / 2.0
        t = top_len / 2.0
        yb = -trap_h / 2.0
        yt =  trap_h / 2.0
    
        wp = (
            cq.Workplane("XY")
            .moveTo(-b, yb)
            .lineTo( b, yb)
            .lineTo( t, yt)
            .lineTo(-t, yt)
            .close()
        )
    
        # Extrude then center in Z by shifting -width/2
        result = wp.extrude(width_z).translate((0, 0, -width_z / 2.0))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00985494/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00985494/gpt_generated.step')
