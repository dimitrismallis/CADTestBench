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
        rect_length = 0.75
        rect_width = 0.75
        semicircle_diameter = 0.75
        height = 0.16071
        hole_diameter = semicircle_diameter / 4  # 0.1875
    
        # Create the U-shaped profile
        tag = (
            cq.Workplane("XY")
            # Start with rectangle
            .rect(rect_length, rect_width)
            # Add semi-circle at bottom (Y- direction)
            .moveTo(0, -rect_width/2)
            .radiusArc((0, rect_width/2), semicircle_diameter/2)
            .close()
            # Extrude to create 3D shape
            .extrude(height)
            # Add hole at center of semi-circle (Y=0)
            .faces(">Z")
            .workplane()
            .moveTo(0, 0)
            .hole(hole_diameter, height)
        )
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00031303/gpt_generated.stl')
