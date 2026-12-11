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
        s = 0.32592   # side length
        h = 0.023387  # extrusion height
    
        # Combined shape: square + right-angle triangle on top
        # Square vertices: (0,0), (s,0), (s,s), (0,s)
        # Triangle attached to top of square:
        #   - base of triangle = top edge of square: (0,s) to (s,s)
        #   - right angle at (s, s)
        #   - second leg goes up: (s, s) to (s, 2s)
        #   - hypotenuse: (s, 2s) to (0, s)
        # Combined pentagon: (0,0) -> (s,0) -> (s,2s) -> (0,s) -> (0,0)
        # Wait, let me re-trace:
        # (0,0) -> (s,0) -> (s,s) -> (s,2s) -> (0,s) -> (0,0)
        # But (s,s) is interior to the shape... 
        # Actually the combined outline is:
        # (0,0) -> (s,0) -> (s, 2s) -> (0, s) -> (0,0)
        # This is a quadrilateral (irregular rhombus/parallelogram-like shape)
    
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(s, 0)
            .lineTo(s, 2 * s)
            .lineTo(0, s)
            .close()
            .extrude(h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00672359/gpt_generated.stl')
