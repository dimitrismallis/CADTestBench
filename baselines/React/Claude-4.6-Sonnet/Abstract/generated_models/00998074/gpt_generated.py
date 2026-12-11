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
        R = 5.0          # circle (bulb) radius
        W = 3.0          # rectangle width
        half_w = W / 2.0
        H = 7 * W        # rectangle height = 21
    
        # The rectangle bottom corners lie on the circle
        # x = ±half_w, y = sqrt(R^2 - half_w^2)
        y_junction = math.sqrt(R**2 - half_w**2)  # ≈ 4.77
    
        # Rectangle top y
        y_top = y_junction + H  # ≈ 25.77
    
        # Small hole parameters
        hole_r = 0.6
        hole_y = y_top - 2.5  # near the top of rectangle
    
        # Build the thermometer profile using Sketch API
        # Trace the outer boundary as a closed wire:
        # Start at (-half_w, y_junction), go counterclockwise
    
        # The arc goes from (half_w, y_junction) around the bottom to (-half_w, y_junction)
        # Arc midpoint (bottom of circle): (0, -R)
    
        s = (
            cq.Sketch()
            # Outer profile: rectangle top + sides + arc for bulb
            .segment((-half_w, y_junction), (-half_w, y_top))   # left side up
            .segment((-half_w, y_top), (half_w, y_top))          # top edge
            .segment((half_w, y_top), (half_w, y_junction))      # right side down
            # Arc from (half_w, y_junction) around bottom to (-half_w, y_junction)
            # Using 3-point arc: start, midpoint (bottom of circle), end
            .arc((half_w, y_junction), (0, -R), (-half_w, y_junction))
            .assemble(tag="face")
            # Subtract small circle hole near top
            .reset()
            .push([(0, hole_y)])
            .circle(hole_r, mode="s")
        )
    
        # Extrude to small depth
        depth = 2.0
        result = cq.Workplane("XY").placeSketch(s).extrude(depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00998074/gpt_generated.stl')
