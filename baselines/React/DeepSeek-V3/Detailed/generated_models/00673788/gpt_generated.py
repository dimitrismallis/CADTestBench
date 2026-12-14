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
        # Create the base square and extrude it
        result = cq.Workplane("XY").rect(1.5, 1.5).extrude(0.09375)
    
        # Create the triangle sketch to cut out from bottom-right corner
        triangle = (
            cq.Sketch()
            .segment((1.5, 0), (0.375, 0))  # Bottom edge (1.5 - 1.125 = 0.375)
            .segment((0.375, 0), (1.5, 1.3125))  # Diagonal to right edge
            .segment((1.5, 1.3125), (1.5, 0))  # Back to start
            .assemble()  # Convert to face
        )
    
        # Cut the triangle through the entire part
        result = result.faces("<Z").workplane().placeSketch(triangle).cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00673788/gpt_generated.stl')
