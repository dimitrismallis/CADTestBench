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
        # Triangle parameters
        base = 0.150756       # base length
        height = 1.5          # height from base to apex
        extrude_h = 0.188445  # extrusion depth
    
        # Isosceles triangle vertices:
        # Base centered at origin along X axis
        # Apex at top (y = height)
        half_base = base / 2.0
    
        # Vertices:
        # Bottom-left: (-half_base, 0)
        # Bottom-right: (half_base, 0)
        # Apex: (0, height)
    
        result = (
            cq.Workplane("XY")
            .moveTo(-half_base, 0)
            .lineTo(half_base, 0)
            .lineTo(0, height)
            .close()
            .extrude(extrude_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670466/gpt_generated.stl')
