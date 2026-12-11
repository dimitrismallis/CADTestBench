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
        # Create the ring by making a donut shape
        ring = (
            cq.Workplane("XY")
            .circle(20)          # Outer diameter
            .circle(18)          # Inner diameter (creates hole)
            .extrude(2)          # Extrude to create thickness
        )
    
        # Create three holes in triangular pattern on top
        result = (
            ring.faces(">Z").workplane()  # Select top face
            .pushPoints([  # Triangle points
                (10, 0),    # Right point
                (-5, 8.66), # Top-left point (8.66 = 10*sin(60°))
                (-5, -8.66) # Bottom-left point
            ])
            .hole(1.5)  # Hole diameter smaller than ring width (2mm)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00521000/gpt_generated.stl')
