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
        # --- First right trapezoid ---
        # Right trapezoid: vertices at (0,0), (20,0), (20,15), (0,12)
        # The right angles are at (0,0) and (20,0) and (20,15) — actually
        # A right trapezoid has exactly two right angles.
        # Let's define: bottom-left (0,0), bottom-right (20,0), top-right (20,15), top-left (0,15)
        # But that's a rectangle. For a right trapezoid:
        # bottom-left (0,0), bottom-right (20,0), top-right (12,15), top-left (0,15)
        # Right angles at bottom-left and top-left (left side is vertical)
    
        trap1_pts = [
            (0, 0),
            (20, 0),
            (12, 15),
            (0, 15),
        ]
        extrude1 = 25  # substantial extrusion depth
    
        # Build first trapezoid by drawing the profile on XY plane and extruding along Z
        trap1 = (
            cq.Workplane("XY")
            .moveTo(trap1_pts[0][0], trap1_pts[0][1])
            .lineTo(trap1_pts[1][0], trap1_pts[1][1])
            .lineTo(trap1_pts[2][0], trap1_pts[2][1])
            .lineTo(trap1_pts[3][0], trap1_pts[3][1])
            .close()
            .extrude(extrude1)
        )
    
        # --- Second right trapezoid (slightly larger, much less extruded) ---
        # Slightly larger: bottom=22, top=14, height=17
        # Same right-trapezoid shape
        trap2_pts = [
            (0, 0),
            (22, 0),
            (14, 17),
            (0, 17),
        ]
        extrude2 = 6  # substantially less extruded
    
        # The second trapezoid attaches to the side of the first.
        # The first trapezoid's "right" side (at x=20 bottom, x=12 top) is a slanted face.
        # Let's attach to the flat left face (x=0 plane, from y=0 to y=15, z=0 to z=25).
        # We'll place the second trapezoid on the opposite side (negative X direction).
        # The second trapezoid will be mirrored and placed at x=0.
    
        # Place second trapezoid on the left side (x=0 face) of the first.
        # We draw it on the YZ plane (normal pointing in -X direction),
        # so it extends in the -X direction from x=0.
        # The second trapezoid profile: bottom along Y axis, height along Z axis.
        # We want it to align with the left face of trap1 (y: 0 to 15, z: 0 to 25).
        # The second shape is slightly larger (height=17, bottom=22) so it overhangs a bit.
    
        # Draw second trapezoid on YZ plane, extruding in -X direction
        # Profile on YZ: 
        #   (y=0, z=0), (y=22, z=0), (y=14, z=17), (y=0, z=17)
        # Extrude in -X direction by extrude2=6
    
        trap2 = (
            cq.Workplane("YZ")
            .moveTo(0, 0)
            .lineTo(22, 0)
            .lineTo(14, 17)
            .lineTo(0, 17)
            .close()
            .extrude(extrude2)  # extrudes in -X direction from YZ plane
        )
    
        # Combine both shapes
        result = trap1.union(trap2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00523882/gpt_generated.stl')
