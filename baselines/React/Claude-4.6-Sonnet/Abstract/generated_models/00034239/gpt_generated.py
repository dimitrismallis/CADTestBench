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
        rect_width = 100
        rect_height = 60
        rect_depth = 10
    
        large_circle_radius = 15
        small_circle_radius = 7
        small_circle_offset = 35  # distance from center to small circle centers
    
        # Create the rectangular base and extrude it
        result = (
            cq.Workplane("XY")
            .rect(rect_width, rect_height)
            .extrude(rect_depth)
        )
    
        # Cut the large circle in the center (top face)
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(large_circle_radius)
            .cutThruAll()
        )
    
        # Cut the left small circle
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(-small_circle_offset, 0)
            .circle(small_circle_radius)
            .cutThruAll()
        )
    
        # Cut the right small circle
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(small_circle_offset, 0)
            .circle(small_circle_radius)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00034239/gpt_generated.stl')
