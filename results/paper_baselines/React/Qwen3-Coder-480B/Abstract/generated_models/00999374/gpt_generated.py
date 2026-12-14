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
        # Create an irregular rhombus sketch
        # Define 4 points for an irregular rhombus
        rhombus_points = [
            (0, 0),
            (40, 10),   # Irregular top point
            (60, 30),   # Irregular right point
            (20, 25)    # Irregular bottom point
        ]
    
        # Create the rhombus and extrude it
        rhombus = cq.Workplane("XY").polyline(rhombus_points).close()
        extruded_rhombus = rhombus.extrude(5)  # Extrude with 5mm thickness
    
        # Create a rectangular prism (smaller to better fit on edge)
        prism = cq.Workplane("XY").box(20, 4, 8)  # length, width, height
    
        # Select the front edge (between points 0 and 1) of the top face
        # First, get the top face
        top_face = extruded_rhombus.faces(">Z")
    
        # Now select the edge between the first two vertices of the rhombus
        # We'll manually calculate the midpoint of this edge
        edge_center_x = (rhombus_points[0][0] + rhombus_points[1][0]) / 2
        edge_center_y = (rhombus_points[0][1] + rhombus_points[1][1]) / 2
    
        # Position the prism so that one end attaches to this edge
        # The prism should extend outward from the rhombus
        # Calculate the direction vector of the edge
        edge_dx = rhombus_points[1][0] - rhombus_points[0][0]
        edge_dy = rhombus_points[1][1] - rhombus_points[0][1]
        edge_length = math.sqrt(edge_dx**2 + edge_dy**2)
    
        # Normalized direction vector
        dir_x = edge_dx / edge_length
        dir_y = edge_dy / edge_length
    
        # Perpendicular vector (to determine attachment direction)
        # Rotating 90 degrees counter-clockwise
        perp_x = -dir_y
        perp_y = dir_x
    
        # Position the prism so its end attaches to the edge
        # Move it along the perpendicular direction by half the prism width
        positioned_prism = prism.translate((
            edge_center_x + perp_x * 2,  # Move along perpendicular
            edge_center_y + perp_y * 2,  # Move along perpendicular
            2.5 + 0  # At mid-height of the rhombus (5/2)
        ))
    
        # Combine both shapes
        result = extruded_rhombus.union(positioned_prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00999374/gpt_generated.stl')
