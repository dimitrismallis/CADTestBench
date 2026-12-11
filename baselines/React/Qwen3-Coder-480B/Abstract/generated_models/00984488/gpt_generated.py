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
        square_size = 10
        extrude_height = 5
    
        # Create the base square
        result = cq.Workplane("XY").rect(square_size, square_size)
    
        # Add a semicircle on top of the square
        # Position at the top center of the square
        semi_circle_radius = square_size / 2
    
        # Create semicircle using three points: left, top, right
        left_point = (-semi_circle_radius, square_size/2)
        top_point = (0, square_size/2 + semi_circle_radius)
        right_point = (semi_circle_radius, square_size/2)
    
        # Add the semicircle to the sketch
        result = result.moveTo(left_point[0], left_point[1]) \
                     .threePointArc(top_point, right_point) \
                     .close()
    
        # Extrude the combined shape
        result = result.extrude(extrude_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00984488/gpt_generated.stl')
