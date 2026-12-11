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
        # Create a trapezoidal prism using the fluent API
        # Define the trapezoid vertices: base=20, top=10, height=8
        result = (
            cq.Workplane("XY")
            .moveTo(-10, -4)  # Start at bottom left
            .lineTo(10, -4)   # Bottom right
            .lineTo(5, 4)     # Top right
            .lineTo(-5, 4)    # Top left
            .close()          # Close the wire back to start
            .extrude(100)     # Extrude by a large amount
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00998283/gpt_generated.stl')
