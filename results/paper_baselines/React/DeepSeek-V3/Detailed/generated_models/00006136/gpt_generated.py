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
        # Define dimensions
        base = 1.04094
        height = 0.465517
        thickness = 0.75
    
        # Create right triangle and extrude
        result = (
            cq.Workplane("XY")
            .polyline([(0, 0), (base, 0), (0, height), (0, 0)])
            .close()
            .extrude(thickness)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00006136/gpt_generated.stl')
