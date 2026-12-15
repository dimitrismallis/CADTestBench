import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        length = 1.5        # X direction
        width = 0.016304    # Y direction
        height = 1.22283    # Z direction
    
        hole_diameter = 0.130435
        hole_radius = hole_diameter / 2
    
        # Spacing between hole centers
        hole_spacing = 0.195652
    
        # First hole position from left edge
        first_hole_from_left = 0.433378
    
        # Box is centered at origin
        # Left edge is at X = -length/2 = -0.75
        # First hole center X:
        x1 = -length/2 + first_hole_from_left  # -0.75 + 0.433378 = -0.316622
        x2 = x1 + hole_spacing                  # -0.120970
        x3 = x2 + hole_spacing                  # 0.074682
    
        # Holes are centered through the width (Y direction) - so Y = 0
        # Holes aligned along the height - axes parallel to Z, going through top/bottom
        # Z position: centered at Z = 0 (through full height)
    
        # Create the base box centered at origin
        result = cq.Workplane("XY").box(length, width, height)
    
        # Add holes through the height (Z axis)
        # Select top face, create workplane, place holes
        result = (
            result
            .faces(">Z")
            .workplane()
            .pushPoints([(x1, 0), (x2, 0), (x3, 0)])
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997373/gpt_generated.stl')
