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
        radius = 20.0
        height = 15.0
    
        # Trapezoid dimensions
        # The trapezoid is centered at the top of the circle
        # Longer base (top) at the outer edge of the circle
        # Shorter base (bottom) closer to center
        trap_top_width = 12.0    # wider base at the top (outer edge)
        trap_bottom_width = 6.0  # narrower base (inner, toward center)
        trap_height = 10.0       # height of trapezoid (radial depth of cutout)
    
        # The trapezoid is positioned so its top edge is at y = radius (top of circle)
        # and extends downward (toward center)
        # Top edge: from (-trap_top_width/2, radius) to (trap_top_width/2, radius)
        # Bottom edge: from (-trap_bottom_width/2, radius - trap_height) to (trap_bottom_width/2, radius - trap_height)
    
        # Create the profile using Sketch API
        # Start with a circle, then subtract the trapezoid
    
        y_top = radius          # top of trapezoid (at circle edge)
        y_bottom = radius - trap_height  # bottom of trapezoid
    
        # Trapezoid vertices (isosceles, centered on Y axis)
        p1 = (-trap_top_width / 2, y_top)
        p2 = (trap_top_width / 2, y_top)
        p3 = (trap_bottom_width / 2, y_bottom)
        p4 = (-trap_bottom_width / 2, y_bottom)
    
        # Use the Sketch API to create circle minus trapezoid
        sketch = (
            cq.Sketch()
            .circle(radius)
            .polygon([p1, p2, p3, p4], mode="s")
        )
    
        result = cq.Workplane("XY").placeSketch(sketch).extrude(height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00681831/gpt_generated.stl')
