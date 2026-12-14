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
        rect_length = 60  # Longer dimension
        rect_width = 30   # Shorter dimension
        hex_base_length = rect_length * 2/3  # 40 (length of base that connects to rectangle)
    
        # For a semi-hexagon, if the base is 40, the height is 40 * sqrt(3) / 2 = 20*sqrt(3) ≈ 34.64
        hex_height = hex_base_length * math.sqrt(3) / 2
    
        # Create the combined profile
        # Rectangle spans from (-30,-15) to (30,15)
        # Semi-hexagon attaches to the right edge (longer edge) of rectangle, starting at bottom
    
        # Points for the complete profile:
        points = [
            (-rect_length/2, -rect_width/2),  # Bottom-left of rectangle
            (rect_length/2, -rect_width/2),   # Bottom-right of rectangle (start of semi-hexagon)
            (rect_length/2 + hex_height, -rect_width/2 + hex_base_length/2),  # Peak point of semi-hexagon
            (rect_length/2, rect_width/2),    # Top-right of rectangle (end of semi-hexagon)
            (-rect_length/2, rect_width/2)    # Top-left of rectangle
        ]
    
        # Wait, I had the orientation wrong. Let me reconsider.
        # The semi-hexagon's base (40 units) connects to the right edge of rectangle (which is 30 units tall)
        # But the rectangle's right edge is only 30 units, less than 40.
        # So the semi-hexagon must extend beyond the rectangle's height.
    
        # Let me redefine:
        # Rectangle: 60 (length) x 30 (width)
        # Semi-hexagon base: 40 units, attached to the 60-unit-long edge
        # So it attaches to either top or bottom edge (both are 60 units long)
        # Let's attach it to the bottom edge
    
        rect_length = 60
        rect_width = 30
        hex_base_length = rect_length * 2/3  # 40
    
        # Height of semi-hexagon
        hex_height = hex_base_length * math.sqrt(3) / 2  # ≈ 34.64
    
        # Points for the complete profile:
        points = [
            (-rect_length/2, -rect_width/2),  # Bottom-left of rectangle
            (-rect_length/2 + (rect_length - hex_base_length)/2, -rect_width/2),  # Start of semi-hexagon
            (0, -rect_width/2 - hex_height),  # Peak of semi-hexagon
            (rect_length/2 - (rect_length - hex_base_length)/2, -rect_width/2),  # End of semi-hexagon
            (rect_length/2, -rect_width/2),   # Bottom-right of rectangle
            (rect_length/2, rect_width/2),    # Top-right of rectangle
            (-rect_length/2, rect_width/2)    # Top-left of rectangle
        ]
    
        # Create sketch and extrude
        s = cq.Sketch()
        s = s.polygon(points)
        result = cq.Workplane("XY").placeSketch(s).extrude(10)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00996368/gpt_generated.stl')
