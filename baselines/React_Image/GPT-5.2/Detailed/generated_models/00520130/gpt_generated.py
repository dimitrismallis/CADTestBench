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
        # Main block dimensions
        L = 1.05   # X length
        W = 0.375  # Y width
        H = 0.9    # Z height
    
        # Side protrusion rectangle dimensions (in the face's local 2D coords)
        side_len = 0.6   # along Y on the side faces (local X axis on YZ plane)
        side_wid = 0.15  # along Z on the side faces (local Y axis on YZ plane)
    
        main = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # Add protrusions on left and right faces, extruding outward from the body
        result = (
            main
            .faces("<X").workplane(centerOption="CenterOfMass")
            .rect(side_len, side_wid)
            .extrude(0.9)  # outward from left face (toward -X)
    
            .faces(">X").workplane(centerOption="CenterOfMass")
            .rect(side_len, side_wid)
            .extrude(0.9)  # outward from right face (toward +X)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520130/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520130/gpt_generated.step')
