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
        rect_width = 20
        rect_height = 30
        semi_circle_radius = rect_width/2
        cutout_radius = semi_circle_radius/4  # 1/4th of semi-circle diameter
        thickness = 5
    
        # Create base U-shape
        tag = (
            cq.Workplane("XY")
            # Start with rectangle (centered)
            .rect(rect_width, rect_height)
            # Add semi-circle at bottom (properly connected)
            .moveTo(0, -rect_height/2)  # Bottom center of rectangle
            .radiusArc((0, -rect_height/2 - semi_circle_radius), -semi_circle_radius)
            .close()
            # Extrude to 3D
            .extrude(thickness)
        )
    
        # Add circular cutout at center of semi-circle's flat side
        tag = (
            tag.faces("<Z")  # Select bottom face
            .workplane()
            .moveTo(0, -rect_height/2)  # Center of flat side of semi-circle
            .hole(2 * cutout_radius, thickness)  # Through hole matching thickness
        )
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00031303/gpt_generated.stl')
