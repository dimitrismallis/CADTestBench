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
        # Create balanced L-shape profile with equal thickness legs
        l_shape = (
            cq.Workplane("XY")
            .moveTo(0, 0)          # Start at origin
            .hLine(0.75)           # Right 0.75 units (horizontal leg)
            .vLine(0.375)          # Up 0.375 units (thickness)
            .hLine(-0.375)         # Left 0.375 units (to create L corner)
            .vLine(0.375)          # Up another 0.375 units (total vertical leg = 0.75)
            .hLine(-0.375)         # Left remaining 0.375 units
            .vLine(-0.75)          # Down full height to close
            .close()               # Close the shape
            .extrude(0.1875)       # Extrude to specified height
        )
        return l_shape
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00520150/gpt_generated.stl')
