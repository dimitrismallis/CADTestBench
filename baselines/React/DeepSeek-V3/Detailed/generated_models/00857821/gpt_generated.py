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
        # Define parameters
        diameter = 0.374906
        height = 0.1875
    
        # Create heart shape using Workplane operations
        heart = (
            cq.Workplane("XY")
            # Start with circle
            .moveTo(diameter/2, diameter*2 - 0.187124)
            .circle(diameter/2)
            # Add polygon
            .moveTo(0, 0)
            .polyline([(0, 0), (0, diameter), ((diameter*0.7) + 0.01883 - 0.0001, diameter)])
            .close()
            # Combine into single wire
            .combine()
            # Extrude and center
            .extrude(height)
            .translate((0, -diameter/2, -height/2))
        )
    
        return heart
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00857821/gpt_generated.stl')
