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
        triangle_height = 50
        base_width = 40
        top_cut_height = 40  # Height where we cut off the top
        corner_radius = 5    # Radius for rounding bottom corners
        hole_diameter = 3    # Diameter of holes near corners
        extrude_depth = 10   # Depth of extrusion
    
        # Create workplane
        wp = cq.Workplane("XY")
    
        # Calculate key points
        bottom_left = (-base_width/2, 0)
        bottom_right = (base_width/2, 0)
        top_center = (0, triangle_height)
    
        # Calculate intersection points for the cut line
        # Using similar triangles:
        # At height top_cut_height, the half-width is:
        # (triangle_height - top_cut_height) / triangle_height * (base_width/2)
        remaining_height = triangle_height - top_cut_height
        cut_half_width = remaining_height / triangle_height * (base_width/2)
        cut_left_x = -cut_half_width
        cut_right_x = cut_half_width
    
        # Create the profile using lines
        # Start at bottom left (offset for corner radius)
        profile = (wp
                   .moveTo(bottom_left[0] + corner_radius, bottom_left[1])
                   # Bottom line to right (leaving space for corner radius)
                   .lineTo(bottom_right[0] - corner_radius, bottom_right[1])
                   # Right side to cut line
                   .lineTo(cut_right_x, top_cut_height)
                   # Cut line across top
                   .lineTo(cut_left_x, top_cut_height)
                   # Left side back to start position (with offset for corner radius)
                   .lineTo(bottom_left[0] + corner_radius, bottom_left[1]))
    
        # Close and extrude
        result = profile.close().extrude(extrude_depth)
    
        # Apply fillets to the bottom corners
        # Select the bottom horizontal edge and apply fillet
        result = result.faces("<Z").edges().fillet(corner_radius)
    
        # Add holes near each corner
        # Hole near bottom left corner
        hole_left_x = -base_width/2 + 6
        hole_left_y = 3
    
        # Hole near bottom right corner
        hole_right_x = base_width/2 - 6
        hole_right_y = 3
    
        # Hole near top left cut corner
        hole_top_x = cut_left_x + 3
        hole_top_y = top_cut_height - 3
    
        # Create holes
        result = (result
                  .faces(">Z")  # Select top face for drilling holes
                  .workplane()
                  .pushPoints([
                      (hole_left_x, hole_left_y),
                      (hole_right_x, hole_right_y),
                      (hole_top_x, hole_top_y)
                  ])
                  .hole(hole_diameter))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00998356/gpt_generated.stl')
