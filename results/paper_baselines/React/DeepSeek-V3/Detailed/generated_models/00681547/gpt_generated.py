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
        length = 0.043025
        width = 0.985934
        extrude_height = 1.39258
    
        # Calculate cut parameters
        cut_width = (width - 0.563939) / 2  # 0.2109975
        cut_height = cut_width  # Making the cuts symmetrical
    
        # Create base rectangle with corner cuts
        tile = (
            cq.Workplane("XY")
            .moveTo(-width/2, -length/2)  # Start at bottom left
            .lineTo(-width/2, length/2 - cut_height)  # Up left side to cut start
            .lineTo(-width/2 + cut_width, length/2)  # Diagonal cut
            .lineTo(width/2 - cut_width, length/2)  # Across top
            .lineTo(width/2, length/2 - cut_height)  # Diagonal cut
            .lineTo(width/2, -length/2)  # Down right side
            .close()  # Complete the wire
            .extrude(extrude_height)  # Create 3D solid
        )
    
        return tile
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00681547/gpt_generated.stl')
