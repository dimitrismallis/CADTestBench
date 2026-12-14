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
        side_length = 30.0
        semicircle_diameter = side_length * 2/3  # 20mm
        extrude_height = 10.0
        radius = semicircle_diameter/2
    
        # Calculate triangle vertices for downward pointing equilateral triangle
        height = (math.sqrt(3) / 2) * side_length
    
        # Create the profile with triangle and semicircular cutout
        profile = (
            cq.Workplane("XY")
            # Draw the equilateral triangle pointing downward
            .moveTo(0, 0)  # Bottom vertex (where semicircle will be)
            .lineTo(side_length/2, height)  # Right vertex
            .lineTo(-side_length/2, height)  # Left vertex
            .close()
            # Now cut the semicircle from the bottom
            # Move to start of semicircle arc
            .moveTo(-radius, 0)
            # Draw three point arc for semicircle (opening upward to be cut out)
            .threePointArc((0, -radius), (radius, 0))
            # Close to form the cutout area (this will be subtracted)
            .close()
            # The above creates a wire; we need to cut it from the triangle
            # But since we're in the same chain, the second closed wire will be subtracted
        )
    
        # Actually, let me be more explicit about the cutting operation
        # First create triangle
        triangle = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(side_length/2, height)
            .lineTo(-side_length/2, height)
            .close()
        )
    
        # Create the profile by building the triangle and then cutting the semicircle
        profile = (
            cq.Workplane("XY")
            # Draw triangle
            .moveTo(0, 0)
            .lineTo(side_length/2, height)
            .lineTo(-side_length/2, height)
            .close()
            # Move to draw semicircle to be cut
            .moveTo(-radius, 0)
            .threePointArc((0, -radius), (radius, 0))
            .end()  # End the current wire
            # Now we have two wires, the second one will be treated as a cut
        )
    
        # Let me try a cleaner approach using pending wires
        profile = (
            cq.Workplane("XY")
            # Draw the triangle
            .polyline([(0, 0), (side_length/2, height), (-side_length/2, height)])
            .close()
            # Draw the semicircle to be cut
            .moveTo(-radius, 0)
            .threePointArc((0, -radius), (radius, 0))
            .close()
        )
    
        # Extrude to create 3D object
        final_result = profile.extrude(extrude_height)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00998714/gpt_generated.stl')
