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
        # Parameters
        box_width = 80.0      # width of the box
        box_depth = 40.0      # depth of the box (height/2 of width)
        base_thickness = 3.0  # small extrusion depth for the base
        wall_thickness = 3.0  # thickness of the walls
        wall_height = 20.0    # height of the walls
        inner_fillet = 2.0    # fillet radius for inside corners of walls
    
        # Step 1: Create the base
        # Width is twice its height (depth), so width=80, depth=40
        base = (
            cq.Workplane("XY")
            .rect(box_width, box_depth)
            .extrude(base_thickness)
        )
    
        # Step 2: On top of the base, sketch the wall profile using two concentric rectangles
        # Outer rectangle: same as base footprint (80 x 40)
        # Inner rectangle: (80 - 2*wall_thickness) x (40 - 2*wall_thickness) = 74 x 34
        inner_width = box_width - 2 * wall_thickness
        inner_depth = box_depth - 2 * wall_thickness
    
        # Use Sketch API to create two concentric rectangles with fillet on inner corners
        wall_sketch = (
            cq.Sketch()
            .rect(box_width, box_depth)           # outer rectangle (additive)
            .rect(inner_width, inner_depth, mode="s")  # inner rectangle (subtractive = hollow)
        )
    
        # Apply fillet to the inner corners
        # After subtracting inner rect, we need to fillet the inner corners
        # We'll use the Sketch API's fillet on vertices
        # The inner rectangle creates 4 inner vertices - we need to select them
        # Use a different approach: build the sketch with vertices and fillet
    
        # Alternative: use Sketch with explicit vertex selection for inner fillet
        wall_sketch2 = (
            cq.Sketch()
            .rect(box_width, box_depth)
            .vertices()
            .fillet(1.0)          # small outer corner fillet
            .reset()
            .rect(inner_width, inner_depth, mode="s")
            .vertices()
            .fillet(inner_fillet)  # inner corner fillet
            .reset()
        )
    
        # Extrude the wall sketch on top of the base
        result = (
            base
            .faces(">Z")
            .workplane()
            .placeSketch(wall_sketch2)
            .extrude(wall_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00998749/gpt_generated.stl')
