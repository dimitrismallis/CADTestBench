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
        rect_width = 0.399631
        rect_height = 0.091591
        extrude_depth = 0.133054
        hex_length = rect_width * 2/3  # 0.266421
        hex_max_width = 0.188808
    
        # Create the complete 2D profile
        # Start with the rectangle, then add the semi-hexagon on top
        profile = (
            cq.Workplane("XY")
            # Start at bottom left corner
            .moveTo(0, 0)
            # Draw the rectangle counter-clockwise
            .hLine(rect_width)      # Bottom edge
            .vLine(rect_height)     # Right edge
            # Now we're at top-right of rectangle (rect_width, rect_height)
            # Move left to where the semi-hexagon starts
            .hLine(-(rect_width - hex_length))  # Move to start of hex section
            # Now draw the semi-hexagon (3 sides of hexagon)
            # Point 1: peak of the semi-hexagon
            .lineTo(hex_length/2, rect_height + hex_max_width)
            # Point 2: end of semi-hexagon
            .lineTo(0, rect_height)
            # Close back to start
            .close()
        )
    
        # Extrude the profile
        result = profile.extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00996368/gpt_generated.stl')
