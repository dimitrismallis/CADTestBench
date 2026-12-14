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
        # Dimensions
        base = 0.95149
        height = 0.15482
        thickness = 0.11183
    
        # Create and extrude the triangle
        result = (
            cq.Workplane("XY")
            .moveTo(0, height/2)          # Start at apex
            .lineTo(-base/2, -height/2)   # Draw to left base
            .lineTo(base/2, -height/2)    # Draw to right base
            .close()                      # Close back to apex
            .extrude(thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00520453/gpt_generated.stl')
