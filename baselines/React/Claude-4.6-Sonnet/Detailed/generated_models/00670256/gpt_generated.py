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
        # Dimensions
        outer_w = 0.1875
        outer_h = 0.1875
        extrusion = 0.75
        padding = 0.014063
    
        # Inner dimensions
        inner_w = outer_w - 2 * padding
        inner_h = outer_h - 2 * padding
    
        # Create the hollow rectangular pipe profile
        # Outer rectangle minus inner rectangle
        outer_rect = cq.Workplane("XY").rect(outer_w, outer_h)
        inner_rect = cq.Workplane("XY").rect(inner_w, inner_h)
    
        # Create the pipe by extruding the outer rect and cutting the inner
        pipe = (
            cq.Workplane("XY")
            .rect(outer_w, outer_h)
            .extrude(extrusion)
            .faces(">Z")
            .workplane()
            .rect(inner_w, inner_h)
            .cutThruAll()
        )
    
        # Rotate 90 degrees around the X-axis
        pipe = pipe.rotate((0, 0, 0), (1, 0, 0), 90)
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670256/gpt_generated.stl')
