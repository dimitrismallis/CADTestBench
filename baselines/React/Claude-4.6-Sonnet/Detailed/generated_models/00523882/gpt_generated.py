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
        # First right trapezoid parameters
        base1 = 1.11043
        top1 = 0.55953
        height1 = 0.625913
        width1 = 1.0011  # extrusion along Y
    
        # Second right trapezoid parameters
        base2 = 1.27908
        top2 = 0.619642
        height2 = 0.75
        width2 = 0.201835  # extrusion along Y
    
        # Create first right trapezoid profile in XZ plane
        # Vertices: bottom-left, bottom-right, top-right, top-left
        # Right angle at bottom-left and top-left (vertical left side)
        trap1_pts = [
            (0, 0),
            (base1, 0),
            (top1, height1),
            (0, height1),
        ]
    
        # Build first trapezoid: profile in XZ plane, extrude along Y
        trap1 = (
            cq.Workplane("XZ")
            .moveTo(trap1_pts[0][0], trap1_pts[0][1])
            .lineTo(trap1_pts[1][0], trap1_pts[1][1])
            .lineTo(trap1_pts[2][0], trap1_pts[2][1])
            .lineTo(trap1_pts[3][0], trap1_pts[3][1])
            .close()
            .extrude(width1)
        )
    
        # Create second right trapezoid profile in XZ plane
        trap2_pts = [
            (0, 0),
            (base2, 0),
            (top2, height2),
            (0, height2),
        ]
    
        # Build second trapezoid: profile in XZ plane, extrude along Y
        # Then translate to attach to the side of the first trapezoid
        # The second trapezoid will be placed at Y = width1 (end face of first)
        # Center the second trapezoid relative to the first in X and Z
        # Align vertical sides (x=0) and center in Z
    
        # Centering offset in Z: (height2 - height1) / 2
        z_offset = -(height2 - height1) / 2.0  # shift so centers align in Z
        x_offset = -(base2 - base1) / 2.0      # shift so centers align in X
    
        trap2 = (
            cq.Workplane("XZ")
            .moveTo(trap2_pts[0][0], trap2_pts[0][1])
            .lineTo(trap2_pts[1][0], trap2_pts[1][1])
            .lineTo(trap2_pts[2][0], trap2_pts[2][1])
            .lineTo(trap2_pts[3][0], trap2_pts[3][1])
            .close()
            .extrude(width2)
        )
    
        # Translate trap2 to attach to the side of trap1
        # trap1 extrudes from Y=0 to Y=-width1 (XZ plane extrudes in -Y by default)
        # Let me check: XZ plane extrudes along Y... 
        # Actually in CadQuery, XZ plane has normal along Y, so extrude goes in +Y direction
        # trap1 goes from Y=0 to Y=width1
        # We want trap2 to be on the other side or same side
    
        # Let's place trap2 at Y = -width2 (on the other side, Y=0 face)
        # Or at Y = width1 (at the end face)
        # "Attach to one side" - let's use Y = width1 side
    
        # trap2 currently goes from Y=0 to Y=width2
        # We need it to go from Y=width1 to Y=width1+width2
        # So translate by (x_offset, width1, z_offset)
    
        trap2 = trap2.translate((x_offset, width1, z_offset))
    
        # Combine both trapezoids
        result = trap1.union(trap2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00523882/gpt_generated.stl')
