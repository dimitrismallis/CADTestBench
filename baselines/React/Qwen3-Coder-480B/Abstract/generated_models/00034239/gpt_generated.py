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
        # Define parameters
        rect_length = 100
        rect_width = 50
        extrude_height = 10
    
        large_hole_diameter = 30
        small_hole_diameter = 10
        small_hole_offset = 25  # Distance from center to small holes
    
        # Create the base rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(extrude_height)
            # Add large hole in the center
            .faces(">Z")
            .workplane()
            .circle(large_hole_diameter / 2)
            .cutThruAll()
            # Add small hole on the left
            .faces(">Z")
            .workplane()
            .center(-small_hole_offset, 0)
            .circle(small_hole_diameter / 2)
            .cutThruAll()
            # Add small hole on the right (reset workplane to center first)
            .faces(">Z")
            .workplane()  # This resets to the center of the face
            .center(small_hole_offset, 0)
            .circle(small_hole_diameter / 2)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00034239/gpt_generated.stl')
