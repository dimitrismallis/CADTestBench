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
        # Thermometer parameters
        bulb_diameter = 0.358436
        bulb_radius = bulb_diameter / 2  # 0.179218
    
        stem_width = 0.192347   # narrow dimension of rectangle
        stem_length = 0.592709  # long dimension of rectangle (vertical)
    
        overlap = 0.02193  # how much rectangle bottom overlaps circle
    
        hole_diameter = 0.052367
        hole_radius = hole_diameter / 2
        hole_from_top = 0.048552  # distance from top edge to hole center
    
        extrude_depth = 0.029536
    
        # The bulb (circle) is centered at origin
        # The stem (rectangle) extends upward
        # Rectangle bottom is at: bulb_radius - overlap (above center of bulb)
        # Wait: "bottom of rectangle touches the circle but overlaps by 0.02193"
        # The circle top is at y = bulb_radius = 0.179218
        # The rectangle bottom overlaps by 0.02193, so rectangle bottom is at:
        # y = bulb_radius - overlap = 0.179218 - 0.02193 = 0.157288
    
        rect_bottom_y = bulb_radius - overlap  # 0.157288
        rect_top_y = rect_bottom_y + stem_length  # 0.157288 + 0.592709 = 0.749997
        rect_center_y = (rect_bottom_y + rect_top_y) / 2
    
        # Hole position: 0.048552 from top edge
        hole_y = rect_top_y - hole_from_top  # 0.749997 - 0.048552 = 0.701445
    
        # Create the 2D profile using Sketch API
        # We'll create the union of circle and rectangle, then subtract the hole
    
        # Use the Sketch API to build the profile
        # The profile is: circle union rectangle, minus small hole
    
        # Let's use the Workplane approach with 2D operations
        # We'll create the combined shape using boolean operations on 2D wires
    
        # Approach: Use cq.Sketch to create the profile
        import cadquery as cq
    
        # Create the bulb circle as a face
        bulb = cq.Workplane("XY").circle(bulb_radius)
    
        # Create the stem rectangle
        # Rectangle centered at rect_center_y, width = stem_width, height = stem_length
        stem = cq.Workplane("XY").center(0, rect_center_y).rect(stem_width, stem_length)
    
        # We need to create a combined 2D profile
        # Let's use the Sketch API
    
        sketch = (
            cq.Sketch()
            # Add the bulb circle
            .circle(bulb_radius, mode="a")
            # Add the stem rectangle
            .push([(0, rect_center_y)])
            .rect(stem_width, stem_length, mode="a")
            # Subtract the small hole near the top
            .push([(0, hole_y)])
            .circle(hole_radius, mode="s")
        )
    
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00998074/gpt_generated.stl')
