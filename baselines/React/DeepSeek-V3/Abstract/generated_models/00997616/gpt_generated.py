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
        # Parameters
        rect_width = 40
        rect_height = 20
        triangle_height = 15
        corner_cut_size = 8
        plate_thickness = 5
        edge_fillet = 1.0  # Reduced fillet radius
    
        # Start with rectangle
        plate = (
            cq.Workplane("XY")
            .moveTo(-rect_width/2, -rect_height/2)  # Start at bottom-left corner
            .hLineTo(rect_width/2)                  # Draw bottom edge
            .vLineTo(rect_height/2)                 # Draw right side
            .hLineTo(-rect_width/2)                 # Draw top edge
            .vLineTo(-rect_height/2)                # Draw left side
            .close()                                # Close the rectangle
    
            # Add triangle on top
            .moveTo(-rect_width/2, rect_height/2)   # Move to top-left corner
            .lineTo(0, rect_height/2 + triangle_height)  # Draw to triangle peak
            .lineTo(rect_width/2, rect_height/2)    # Draw back to top-right
            .close()                                # Close the triangle
    
            # Cut bottom-left corner (45 degree cut)
            .moveTo(-rect_width/2, -rect_height/2)  # Bottom-left corner
            .lineTo(-rect_width/2 + corner_cut_size, -rect_height/2)  # Right
            .lineTo(-rect_width/2, -rect_height/2 + corner_cut_size)  # Up
            .close()                                # Close cut triangle
    
            # Cut bottom-right corner (45 degree cut)
            .moveTo(rect_width/2, -rect_height/2)   # Bottom-right corner
            .lineTo(rect_width/2 - corner_cut_size, -rect_height/2)  # Left
            .lineTo(rect_width/2, -rect_height/2 + corner_cut_size)  # Up
            .close()                                # Close cut triangle
    
            # Extrude
            .extrude(plate_thickness)
    
            # Add fillets only to main vertical edges (excluding cutout edges)
            .edges("|Z and (not <Y)").fillet(edge_fillet)
        )
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997616/gpt_generated.stl')
