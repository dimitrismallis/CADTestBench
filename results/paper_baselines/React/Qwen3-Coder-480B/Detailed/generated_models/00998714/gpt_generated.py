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
        side_length = 0.929516
        extrude_height = 0.3
        cutout_diameter = 0.619677  # Approximately 2/3 of side length
        cutout_radius = cutout_diameter / 2
    
        # Calculate triangle height
        triangle_height = side_length * math.sqrt(3) / 2
    
        # Create workplane
        wp = cq.Workplane("XY")
    
        # Draw the downward-pointing equilateral triangle
        # Place the triangle with apex at top and base at bottom, centered at origin
        triangle = (
            wp
            .moveTo(0, triangle_height / 2)  # Top vertex
            .lineTo(-side_length / 2, -triangle_height / 2)  # Bottom left vertex
            .lineTo(side_length / 2, -triangle_height / 2)   # Bottom right vertex
            .close()
        )
    
        # Create semicircular cutout at the bottom center
        # The cutout will be a half-circle centered at (0, -triangle_height/2)
        cutout_wp = (
            cq.Workplane("XY")
            .center(0, -triangle_height/2)  # Move to bottom center
            .moveTo(-cutout_radius, 0)  # Start at left of circle
            .radiusArc((cutout_radius, 0), -cutout_radius)  # Arc to right side, negative radius for upward curve
            .close()
        )
    
        # Subtract the cutout from the triangle (both are 2D)
        triangle_with_cutout = triangle.cut(cutout_wp)
    
        # Extrude to create 3D object
        final_result = triangle_with_cutout.extrude(extrude_height)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00998714/gpt_generated.stl')
