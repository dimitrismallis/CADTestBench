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
        sq_size = 50.0       # main square side length
        sq_height = 20.0     # extrusion height of main square (+Z)
    
        rect_width = sq_size / 5   # 10mm - width of side rectangles
        rect_length = sq_size      # same length as square
        rect_height = sq_size      # extrude same extent as square but in -Z
    
        # Create the main square extruded in +Z
        main_body = (
            cq.Workplane("XY")
            .rect(sq_size, sq_size)
            .extrude(sq_height)
        )
    
        # Left rectangle: positioned to the left of the main square
        # Main square spans from -25 to +25 in X
        # Left rectangle center X = -25 - rect_width/2 = -25 - 5 = -30
        left_rect = (
            cq.Workplane("XY")
            .center(-(sq_size / 2 + rect_width / 2), 0)
            .rect(rect_width, rect_length)
            .extrude(sq_height)  # extrude in -Z means we go downward
        )
    
        # Right rectangle: positioned to the right of the main square
        # Right rectangle center X = 25 + rect_width/2 = 25 + 5 = 30
        right_rect = (
            cq.Workplane("XY")
            .center((sq_size / 2 + rect_width / 2), 0)
            .rect(rect_width, rect_length)
            .extrude(sq_height)
        )
    
        # The side rectangles should extrude in the OPPOSITE direction (-Z)
        # So they go from Z=0 down to Z=-sq_height
        # We can achieve this by extruding with both=False and using negative extrude
        # or by translating them
    
        # Let's redo with correct direction: extrude in -Z for side rects
        left_rect = (
            cq.Workplane("XY")
            .center(-(sq_size / 2 + rect_width / 2), 0)
            .rect(rect_width, rect_length)
            .extrude(sq_height, both=False)
        )
        # Translate left_rect down by sq_height to make it go in -Z
        left_rect_solid = left_rect.translate((0, 0, -sq_height))
    
        right_rect = (
            cq.Workplane("XY")
            .center((sq_size / 2 + rect_width / 2), 0)
            .rect(rect_width, rect_length)
            .extrude(sq_height, both=False)
        )
        right_rect_solid = right_rect.translate((0, 0, -sq_height))
    
        # Combine all parts
        result = main_body.union(left_rect_solid).union(right_rect_solid)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520130/gpt_generated.stl')
