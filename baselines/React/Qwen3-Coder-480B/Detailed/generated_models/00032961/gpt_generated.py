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
        length = 1.49973
        width = 0.16071
        extrude_height = 0.05357
        hole_diameter = 0.080357
        radius = width / 2  # Radius for the semicircular ends
    
        # Create the 2D profile for the plate (capsule shape)
        # Draw a path that goes around the perimeter
        result = (
            cq.Workplane("XY")
            # Start at the left side, bottom of the rectangle
            .moveTo(-(length/2 - radius), -radius)
            # Draw the bottom line
            .hLine(length - 2*radius)
            # Draw the right semicircle
            .threePointArc(
                (length/2, 0),  # Midpoint of the arc
                (length/2 - radius, radius)  # End point
            )
            # Draw the top line
            .hLine(-(length - 2*radius))
            # Draw the left semicircle
            .threePointArc(
                (-length/2, 0),  # Midpoint of the arc
                (-(length/2 - radius), -radius)  # Back to start
            )
            # Close the wire
            .close()
            # Extrude to 3D
            .extrude(extrude_height)
        )
    
        # Add holes near the center of each semicircular end
        # Hole at the right end
        result = result.faces(">Z").workplane(origin=(length/2 - radius, 0, extrude_height)).hole(hole_diameter)
    
        # Hole at the left end
        result = result.faces(">Z").workplane(origin=( -(length/2 - radius), 0, extrude_height)).hole(hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00032961/gpt_generated.stl')
