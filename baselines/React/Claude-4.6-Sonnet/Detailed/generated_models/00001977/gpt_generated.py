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
        base = 0.20312
        height = 0.20312
        extrude_height = 0.75
    
        # Create the right triangle profile on XY plane
        # Vertices: (0,0), (base, 0), (0, height)
        triangle = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
            .extrude(extrude_height)
        )
    
        # Rotate by -90 degrees around Y-axis
        result = triangle.rotate((0, 0, 0), (0, 1, 0), -90)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00001977/gpt_generated.stl')
