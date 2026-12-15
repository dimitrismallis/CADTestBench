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
        # Define dimensions
        rect_width = 1.30586
        rect_height = 0.616516
        total_height = 1.25576
        triangle_height = total_height - rect_height  # 0.639244
    
        cut_base = 0.019678
        cut_height = 0.101205
        extrude_depth = 0.023051
    
        target_center_x = 0.605354
        target_center_y = -0.75
    
        # Create the sketch
        sketch = cq.Sketch()
    
        # Draw the main profile as a continuous path to form a pentagon
        # Points in order: bottom-left, bottom-right, top-right, apex, top-left
        sketch = sketch.polygon([
            (-rect_width/2 + cut_base, 0),  # Bottom-left (adjusted for cutout)
            (rect_width/2 - cut_base, 0),   # Bottom-right (adjusted for cutout)
            (rect_width/2, rect_height),    # Top-right of rectangle
            (0, total_height),              # Apex of triangle
            (-rect_width/2, rect_height)    # Top-left of rectangle
        ])
    
        # Add the small triangle cutouts at the bottom corners
        # Bottom-left cutout
        sketch = sketch.polygon([
            (-rect_width/2, 0),
            (-rect_width/2 + cut_base, 0),
            (-rect_width/2, cut_height)
        ], mode='s')
    
        # Bottom-right cutout
        sketch = sketch.polygon([
            (rect_width/2, 0),
            (rect_width/2 - cut_base, 0),
            (rect_width/2, cut_height)
        ], mode='s')
    
        # Create workplane and place the sketch
        wp = cq.Workplane("XY").placeSketch(sketch)
    
        # Extrude the sketch
        wp = wp.extrude(extrude_depth)
    
        # Rotate -90 degrees around Z-axis
        wp = wp.rotate((0, 0, 0), (0, 0, 1), -90)
    
        # Calculate bounding box center after rotation
        bbox = wp.val().BoundingBox()
        rotated_center_x = (bbox.xmin + bbox.xmax) / 2
        rotated_center_y = (bbox.ymin + bbox.ymax) / 2
    
        # Translate to desired position
        dx = target_center_x - rotated_center_x
        dy = target_center_y - rotated_center_y
        wp = wp.translate((dx, dy, 0))
    
        return wp
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997616/gpt_generated.stl')
