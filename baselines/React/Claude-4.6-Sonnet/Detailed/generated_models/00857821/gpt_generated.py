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
        diameter = 0.374906
        height = 0.1875
    
        # Circle parameters
        circle_cx = diameter / 2
        circle_cy = diameter * 2 - 0.187124
        circle_r = diameter / 2
    
        # Polygon points
        p0 = (0, 0)
        p1 = (0, diameter)
        p2 = ((diameter * 0.7) + 0.01883 - 0.0001, diameter)
    
        print(f"diameter: {diameter}")
        print(f"circle center: ({circle_cx}, {circle_cy})")
        print(f"circle radius: {circle_r}")
        print(f"polygon points: {p0}, {p1}, {p2}")
        print(f"circle_cy: {circle_cy}")
    
        # Build the 2D profile using direct wire/face construction
        # We'll use the Sketch API to combine circle and polygon
    
        # Create the half-heart shape (circle + triangle polygon)
        # Then mirror to get full heart
    
        # Using Workplane approach: create polygon wire and circle wire, union them
    
        # Let's try with cq.Sketch
        # The polygon is a triangle: (0,0), (0,diameter), (p2x, diameter)
        p2x = (diameter * 0.7) + 0.01883 - 0.0001
    
        # Create sketch with polygon (triangle) and circle combined
        sketch = (
            cq.Sketch()
            .polygon([p0, p1, (p2x, diameter)], mode="a")
            .push([(circle_cx, circle_cy)])
            .circle(circle_r, mode="a")
        )
    
        # Mirror the sketch about Y axis to get full heart
        # Actually let's first see what we get and then mirror
    
        # Build the shape on XY plane
        result = (
            cq.Workplane("XY")
            .placeSketch(sketch)
            .extrude(height)
        )
    
        # Translate to center vertically (move down by height/2)
        result = result.translate((0, 0, -height / 2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00857821/gpt_generated.stl')
