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
        # First trapezoid
        base1 = 1.11043
        top1 = 0.55953
        height1 = 0.625913
        width1 = 1.0011
    
        # Create trapezoid profile using segments
        trapezoid1 = (
            cq.Sketch()
            .segment((base1/2, 0), (-base1/2, 0), "bottom")  # Bottom edge
            .segment((-base1/2, 0), (-top1/2, height1), "left")  # Left side
            .segment((-top1/2, height1), (top1/2, height1), "top")  # Top edge
            .segment((top1/2, height1), (base1/2, 0), "right")  # Right side
            .assemble()  # Convert edges to a face
        )
        part1 = cq.Workplane("XY").placeSketch(trapezoid1).extrude(width1)
    
        # Second trapezoid
        base2 = 1.27908
        top2 = 0.619642
        height2 = 0.75
        width2 = 0.201835
    
        trapezoid2 = (
            cq.Sketch()
            .segment((base2/2, 0), (-base2/2, 0), "bottom")  # Bottom edge
            .segment((-base2/2, 0), (-top2/2, height2), "left")  # Left side
            .segment((-top2/2, height2), (top2/2, height2), "top")  # Top edge
            .segment((top2/2, height2), (base2/2, 0), "right")  # Right side
            .assemble()  # Convert edges to a face
        )
        part2 = cq.Workplane("XY").placeSketch(trapezoid2).extrude(width2)
    
        # Position the second trapezoid on the side of the first
        # Rotate 90 degrees around Y axis and translate to align with first trapezoid
        part2 = part2.rotate((0,0,0), (0,1,0), 90)
        part2 = part2.translate((width1/2 + width2/2, 0, 0))
    
        # Combine both parts
        final_result = part1.union(part2)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00523882/gpt_generated.stl')
