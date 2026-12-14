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
        # Dimensions
        rect_width = 0.75
        rect_height = 0.664347
    
        trap_height = 0.374227      # horizontal extent of trapezoid
        trap_long_base = 0.562673   # longer base (attaches to rectangle end)
        trap_short_base = 0.280836  # shorter base (free end)
    
        extrude_depth = 0.664347
    
        # Build the combined 2D profile as a closed wire
        # Rectangle occupies x: 0 to rect_width, y: 0 to rect_height
        # Trapezoid attaches to the right end (x = rect_width)
        # Right trapezoid: one vertical side, one slanted side
        # The longer base (trap_long_base) runs along the right end of the rectangle
        # Align the bottom of the trapezoid with the bottom of the rectangle (right angle at bottom-right)
    
        # Profile points (going around counterclockwise):
        # Start at bottom-left of rectangle
        # p0: (0, 0)
        # p1: (rect_width, 0)  - bottom-right of rectangle = bottom-right of trapezoid longer base
        # p2: (rect_width, trap_long_base)  - top of trapezoid longer base (right angle corner)
        # p3: (rect_width + trap_height, trap_short_base)  - top-right of trapezoid (slanted side)
        # Wait, this doesn't connect back properly
    
        # Let me reconsider the layout:
        # The trapezoid is attached to the RIGHT end of the rectangle
        # Rectangle: x from 0 to rect_width, y from 0 to rect_height
        # Trapezoid extends to the right from x = rect_width
        # Trapezoid longer base = 0.562673 (vertical, at x = rect_width)
        # Trapezoid shorter base = 0.280836 (vertical, at x = rect_width + trap_height)
        # Right trapezoid: bottom side is horizontal (perpendicular to bases)
    
        # The longer base (0.562673) is less than rect_height (0.664347)
        # So the trapezoid sits within the height of the rectangle
        # Let's align the bottom of the trapezoid with the bottom of the rectangle
    
        # Points for the combined profile:
        # Rectangle corners + trapezoid extension
        # p0: (0, 0) - bottom-left
        # p1: (rect_width, 0) - bottom-right of rect = bottom-right of trap longer base
        # p2: (rect_width + trap_height, 0) - bottom-right of trap (right angle here for right trapezoid)
        # p3: (rect_width + trap_height, trap_short_base) - top-right of trap
        # p4: (rect_width, trap_long_base) - top of trap longer base
        # p5: (rect_width, rect_height) - top-right of rectangle
        # p6: (0, rect_height) - top-left of rectangle
    
        # This creates a combined L-shaped/tiered profile
    
        p0 = (0, 0)
        p1 = (rect_width, 0)
        p2 = (rect_width + trap_height, 0)
        p3 = (rect_width + trap_height, trap_short_base)
        p4 = (rect_width, trap_long_base)
        p5 = (rect_width, rect_height)
        p6 = (0, rect_height)
    
        # Create the profile using CadQuery
        profile = (
            cq.Workplane("XY")
            .moveTo(*p0)
            .lineTo(*p1)
            .lineTo(*p2)
            .lineTo(*p3)
            .lineTo(*p4)
            .lineTo(*p5)
            .lineTo(*p6)
            .close()
            .extrude(extrude_depth)
        )
    
        return profile
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00675498/gpt_generated.stl')
