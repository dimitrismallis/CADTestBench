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
        # Convert meters to millimeters
        cross_section_width = 13.5   # 0.0135m (width of both pieces)
        vertical_height = 900.0      # 0.9m (height of vertical piece)
        extrusion_depth = 36.0       # 0.036m (extrusion depth for both pieces)
        horizontal_width = 240.0     # 0.24m (width of horizontal piece)
        attach_distance_from_top = 150.0  # 0.15m from top to attach horizontal piece
    
        # Create the vertical part
        # This creates a rectangle in XY plane, 13.5mm wide and 900mm tall, extruded 36mm in Z direction
        vertical_part = (
            cq.Workplane("XY")
            .center(0, 0)  # Center at origin
            .rect(cross_section_width, vertical_height)
            .extrude(extrusion_depth)
        )
    
        # Create the horizontal part
        # Position it 150mm below the top of the vertical part
        # Vertical part spans from y = -450 to +450, so 150mm from top is at y = +300
        attachment_y = (vertical_height / 2) - attach_distance_from_top
    
        horizontal_part = (
            cq.Workplane("XY")
            .center(0, attachment_y)  # Center horizontally piece at the attachment point
            .rect(horizontal_width, cross_section_width)  # 240mm wide, 13.5mm tall
            .extrude(extrusion_depth)  # Extrude same amount as vertical piece
        )
    
        # Union the two parts to form the T-shape
        result = vertical_part.union(horizontal_part)
    
        # Apply a slight skew by rotating around the Y axis to make it "skewed"
        result = result.rotate((0, 0, 0), (0, 1, 0), 5)  # 5 degree skew
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00998300/gpt_generated.stl')
