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
        # Create an improved "R" shape
        r_shape = (
            cq.Workplane("XY")
            .moveTo(0, 0)  # Start at bottom left
            .hLine(6)      # Bottom horizontal line
            .vLine(12)     # Vertical line up
            .hLine(-3)     # Partial top horizontal line
            .threePointArc((4.5, 9), (3, 6))  # Better proportioned semicircle
            .lineTo(6, 3)  # Diagonal line down
            .hLine(-1)     # Small counter stroke
            .lineTo(0, 0)  # Back to start
            .close()       # Close the shape
            .extrude(3)    # Extrude to 3mm thickness
        )
        return r_shape
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00520638/gpt_generated.stl')
