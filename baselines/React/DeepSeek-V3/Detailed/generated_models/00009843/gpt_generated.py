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
        # First rectangle (base)
        base = (cq.Workplane("XY")
                .box(1.40217, 0.062517, 0.75, centered=(True, True, False))
               )
    
        # Second rectangle (middle)
        middle = (base.faces(">Z").workplane()
                  .box(1.27174, 0.103421, 0.75, centered=(True, True, False))
                 )
    
        # Trapezoid (top)
        # Calculate trapezoid dimensions based on angle and height
        height = 0.75
        base_width = 1.33696
        angle = 72  # degrees
        top_width = base_width - 2 * (height / math.tan(math.radians(angle/2)))
    
        trapezoid = (middle.faces(">Z").workplane()
                     .moveTo(-base_width/2, 0)
                     .lineTo(base_width/2, 0)
                     .lineTo(top_width/2, height)
                     .lineTo(-top_width/2, height)
                     .close()
                     .extrude(0.11, combine=False)  # Slightly wider than middle rectangle
                    )
    
        # Combine all parts
        result = base.union(middle).union(trapezoid)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00009843/gpt_generated.stl')
