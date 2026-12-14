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
        # Base rectangle dimensions
        base_width = 100.0   # width (X direction)
        base_height = 8.0    # height (Y direction) — width is ~12.5x height
        base_extrude = 3.0   # thin extrusion (Z direction)
    
        # Hole dimensions
        # Each hole should be slightly less than half the base width
        # Half of base_width = 50mm, so each hole ~ 44mm wide
        hole_width = 44.0    # slightly less than half of 100
        hole_height = 5.0    # slightly less than base_height (8mm)
    
        # Gap between the two holes (center gap)
        center_gap = 4.0     # gap between the two holes at center
    
        # Margin from edges
        # Total width used: 2 * hole_width + center_gap = 88 + 4 = 92
        # Remaining: 100 - 92 = 8, so 4mm margin on each side
        side_margin = (base_width - 2 * hole_width - center_gap) / 2  # = 4mm
    
        # Y margin: (8 - 5) / 2 = 1.5mm on each side
        y_margin = (base_height - hole_height) / 2  # = 1.5mm
    
        # Center positions of the two holes
        # Left hole center X: -base_width/2 + side_margin + hole_width/2
        left_hole_cx = -base_width / 2 + side_margin + hole_width / 2
        # = -50 + 4 + 22 = -24
    
        right_hole_cx = base_width / 2 - side_margin - hole_width / 2
        # = 50 - 4 - 22 = 24
    
        # Both holes centered in Y (cy = 0)
        hole_cy = 0.0
    
        # Build the model
        result = (
            cq.Workplane("XY")
            # Create the base thin rectangle
            .rect(base_width, base_height)
            .extrude(base_extrude)
            # Select top face and create workplane
            .faces(">Z")
            .workplane()
            # Left hole
            .center(left_hole_cx, hole_cy)
            .rect(hole_width, hole_height)
            .center(-left_hole_cx, -hole_cy)  # reset center
            # Right hole
            .center(right_hole_cx, hole_cy)
            .rect(hole_width, hole_height)
            .center(-right_hole_cx, -hole_cy)  # reset center
            # Cut both holes through the solid
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00521437/gpt_generated.stl')
