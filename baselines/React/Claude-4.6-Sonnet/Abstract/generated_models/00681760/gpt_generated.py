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
        W = 80.0       # Rectangle larger side (width)
        H = 30.0       # Rectangle height
    
        # Trapezoid dimensions
        trap_longer = W        # longer parallel side = rectangle's larger side = 80mm
        trap_shorter = 50.0    # smaller parallel side (connects to rectangle's top edge)
        trap_height = 40.0     # height of trapezoid
    
        # Extrusion depth (large amount)
        extrude_depth = 100.0
    
        # Build the combined 2D profile as a closed wire in the XY plane
        # The profile will be extruded in the Z direction
    
        # Rectangle vertices (centered on X axis):
        # Bottom-left: (-W/2, 0)
        # Bottom-right: (W/2, 0)
        # Top-right: (W/2, H)
        # Top-left: (-W/2, H)
    
        # Trapezoid vertices (isosceles, smaller base on top of rectangle):
        # The smaller base connects to the rectangle's top edge
        # Smaller base: from (-trap_shorter/2, H) to (trap_shorter/2, H)
        # Larger base: from (-trap_longer/2, H + trap_height) to (trap_longer/2, H + trap_height)
    
        # Combined profile (going around clockwise from bottom-left):
        # 1. (-W/2, 0) - bottom-left of rectangle
        # 2. (W/2, 0)  - bottom-right of rectangle
        # 3. (W/2, H)  - top-right of rectangle = right end of trap smaller base... 
        #    Wait, trap_shorter = 50, so it doesn't span full W=80
        #    The rectangle top edge goes from (-40, H) to (40, H)
        #    The trap smaller base goes from (-25, H) to (25, H)
        #    These don't align perfectly for a single closed profile
    
        # Let me reconsider: make the combined profile as one closed shape
        # The rectangle top edge and trap bottom edge must share the same segment
        # So trap_shorter must equal W for a seamless connection, OR
        # the profile includes the rectangle top edge segments on both sides of the trap
    
        # Actually for a single closed 2D profile:
        # Bottom: rectangle bottom edge
        # Right side: rectangle right edge up to trap connection
        # Trap right slant going up-right to trap longer base right end
        # Trap top: longer base
        # Trap left slant going down-left to trap shorter base left end  
        # Left side: rectangle left edge back down
        # But this only works if the trap smaller base = rectangle width (W)
    
        # Re-reading: "attaching the smaller, parallel edge of the trapezium to one of the larger edges"
        # If trap_shorter = W (same as rectangle larger side), then the entire top of the rectangle
        # is the bottom of the trapezoid. But then "longer side has same length as larger side of rectangle"
        # means trap_longer = W = trap_shorter, which makes it a rectangle, not a trapezoid.
    
        # I think the description means:
        # - Rectangle has two pairs of sides: larger sides (length W) and smaller sides (length H_rect)
        # - Trapezoid longer side = W (same as rectangle's larger side)
        # - The trapezoid's SMALLER side attaches to one of the rectangle's LARGER sides (length W)
        # - But smaller side of trap < longer side of trap = W
        # - So the smaller side < W, and it attaches to the rectangle's larger edge (W)
        # - This means the trap smaller base is centered on the rectangle's top edge
        # - The combined profile is NOT a single simple closed shape unless we include the 
        #   exposed parts of the rectangle's top edge
    
        # For a clean single closed profile, let me interpret it differently:
        # The trapezoid's longer side = W, and this longer side IS the one that connects to the rectangle
        # (i.e., the "larger edges of the rectangle" refers to the rectangle's longer edges)
        # The trapezoid sits with its longer base on the rectangle's top, and the shorter base is at top
        # This gives an "inverted trapezoid" shape (wider at bottom where it meets rectangle, narrower at top)
        # This matches "inverted, trapezoidal prism"!
    
        # So:
        # - Trapezoid longer base = W = 80mm (connects to rectangle top)
        # - Trapezoid shorter base = 50mm (at top, free)
        # - This IS an inverted trapezoid (wider at bottom, narrower at top)
        # - "attaching the smaller, parallel edge to one of the larger edges of the rectangle"
        #   Hmm, but here the LONGER edge connects to the rectangle...
    
        # I'll go with the "inverted trapezoid" interpretation since the description says
        # "inverted, trapezoidal prism" - the trapezoid is inverted (wider at bottom/connection point)
        # The longer base of the trapezoid = W connects to the rectangle's top
        # The shorter base is at the top
    
        # Combined closed profile (single closed wire):
        # Going counterclockwise:
        # 1. (-W/2, 0) bottom-left rect
        # 2. (W/2, 0) bottom-right rect  
        # 3. (W/2, H) top-right rect = right end of trap longer base
        # 4. (trap_shorter/2, H + trap_height) top-right of trap (shorter base)
        # 5. (-trap_shorter/2, H + trap_height) top-left of trap (shorter base)
        # 6. (-W/2, H) top-left rect = left end of trap longer base
        # back to 1
    
        trap_shorter = 50.0
        trap_height = 40.0
    
        # Build profile using polyline
        profile_points = [
            (-W/2, 0),
            (W/2, 0),
            (W/2, H),
            (trap_shorter/2, H + trap_height),
            (-trap_shorter/2, H + trap_height),
            (-W/2, H),
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(profile_points)
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00681760/gpt_generated.stl')
