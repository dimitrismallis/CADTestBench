import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        length = 0.875
        width = 0.15
        height = 1.5
        fillet_radius = 0.07  # Reduced to fit within the rectangle's width
        hole_d = 0.3
        hole_pad = -0.639071  # negative padding as specified
    
        # Create the base sketch: rectangle with two filleted corners on the same long edge
        # We'll fillet the two corners at the bottom edge (y == -width/2)
        s = (
            cq.Sketch()
            .rect(length, width)
            .vertices(lambda v: math.isclose(v.y, -width/2, abs_tol=1e-6))
            .fillet(fillet_radius)
        )
    
        # Extrude the sketch
        solid = cq.Workplane("XY").placeSketch(s).extrude(height)
    
        # Calculate hole positions
        # The rectangle is centered at (0,0), so corners are at:
        # (±length/2, -width/2, z)
        # Holes are on the same side as the fillets (bottom edge, -width/2)
        # Apply negative padding to X and Z (height) as specified
    
        # Evenly space the holes along the long edge, near the rounded corners
        hole_xs = [-(length/2 - fillet_radius) + hole_pad, (length/2 - fillet_radius) - hole_pad]
        hole_y = -width/2 + 0.01  # slightly inside the bottom edge to avoid edge errors
        hole_z = hole_pad  # negative padding from the bottom face
    
        for hx in hole_xs:
            solid = (
                solid
                .faces("<Z")  # bottom face
                .workplane(centerOption="CenterOfMass")
                .center(hx, hole_y)
                .hole(hole_d, depth=height + 0.1)  # ensure through hole
            )
    
        return solid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00986712/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00986712/gpt_generated.step')
