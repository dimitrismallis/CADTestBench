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
        # Create a rectangular base (100mm long, 30mm wide, 5mm thick)
        result = cq.Workplane("XY").rect(100, 30).extrude(5)
    
        # Add two holes close to one end of the rectangle
        result = (result
            .faces(">Z").workplane()  # Select top face and create workplane
            .moveTo(40, 10)  # Position first hole 40mm from center (near end) and offset vertically
            .hole(8)  # First hole (8mm diameter)
            .moveTo(40, -10)  # Second hole same distance from end but opposite side
            .hole(8)  # Second hole
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00033624/gpt_generated.stl')
