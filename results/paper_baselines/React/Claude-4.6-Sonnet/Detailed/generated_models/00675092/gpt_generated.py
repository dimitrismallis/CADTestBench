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
        # Right triangle vertices in the ZX plane:
        # The triangle has base 0.75 (along X) and height 0.75 (along Z)
        # Right angle at origin
        # Vertices: (0,0), (0.75,0), (0,0.75) in XZ coordinates
    
        # We'll work in the XZ plane (which is the ZX plane)
        # Draw the right triangle profile and extrude along Y
    
        # Using the "XZ" plane so X is horizontal and Z is vertical in the sketch
        # The extrusion will go along Y direction
    
        thickness = 0.03
        base = 0.75
        height = 0.75
    
        # Create the triangle in the XZ plane
        result = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
            .extrude(thickness)
        )
    
        # The extrusion goes in the -Y direction by default from XZ plane
        # We need to center it along Y-axis
        # After extrusion from XZ plane, the solid spans Y from 0 to -thickness
        # To center along Y: translate by +thickness/2
        result = result.translate((0, thickness / 2, 0))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00675092/gpt_generated.stl')
