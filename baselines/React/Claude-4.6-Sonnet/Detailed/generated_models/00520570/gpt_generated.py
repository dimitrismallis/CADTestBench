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
        # Dimensions (in meters as units)
        base_width = 0.767871   # bottom width
        top_width = 1.04978     # top width (wider)
        height = 0.576632       # height of trapezoid
        length = 0.012814       # extrusion depth/length
    
        # Center the trapezoid vertically
        half_h = height / 2.0
        half_base = base_width / 2.0
        half_top = top_width / 2.0
    
        # Trapezoid vertices (centered at origin in XY plane)
        # Bottom edge at y = -half_h, top edge at y = +half_h
        pts = [
            (-half_base, -half_h),   # bottom-left
            ( half_base, -half_h),   # bottom-right
            ( half_top,   half_h),   # top-right
            (-half_top,   half_h),   # top-left
        ]
    
        # Create the trapezoidal profile and extrude along Z
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(length)
        )
    
        # Center the extrusion along Z (extrude goes from 0 to length, center it)
        result = result.translate((0, 0, -length / 2.0))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00520570/gpt_generated.stl')
