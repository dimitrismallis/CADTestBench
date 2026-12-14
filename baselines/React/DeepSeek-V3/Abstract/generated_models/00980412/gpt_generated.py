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
        base = 250
        height = 280
        thickness = 20
        wall_thickness = 8
        fillet_radius = 3
        ball_diameter = 57  # Standard pool ball diameter
    
        # Calculate positions for ball markers in triangular pattern
        rows = 5
        marker_positions = []
        for row in range(rows):
            x_spacing = ball_diameter * 0.9
            y_spacing = ball_diameter * 0.866  # sin(60°)
            for col in range(row + 1):
                x = (col - row/2) * x_spacing + base/2
                y = row * y_spacing + 20  # Offset from bottom
                if 0 <= x <= base and 0 <= y <= height:
                    marker_positions.append((x, y))
    
        # Create hollow right triangle
        result = (
            cq.Workplane("XY")
            # Draw outer triangle
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
            # Create hollow version by offsetting inward
            .offset2D(-wall_thickness)
            # Extrude to 3D
            .extrude(thickness)
            # Add chamfer to top edges for ball guidance
            .faces(">Z").edges().chamfer(2)
            # Fillet all edges
            .edges("|Z").fillet(fillet_radius)
            .edges("not |Z").fillet(fillet_radius/2)
            # Add properly positioned ball markers
            .faces(">Z").workplane()
            .pushPoints(marker_positions)
            .circle(5).cutBlind(-3)  # Realistic dimple size and depth
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00980412/gpt_generated.stl')
