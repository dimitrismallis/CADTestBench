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
        base_length = 20
        height_center = base_length * math.sqrt(3) / 2  # Height of equilateral triangle
    
        # Side acute scalene triangles - shorter heights
        height_left = height_center * 0.7
        height_right = height_center * 0.85
    
        # Define the total width for all three triangles
        total_width = base_length * 3  # Three base lengths side by side
    
        # Define vertices for the mountain profile
        # Base points (left to right)
        base_y = 0
        left_base_start = (0, base_y)
        left_base_end = (base_length, base_y)  # End of first triangle base
        center_base_end = (2 * base_length, base_y)  # End of second triangle base
        right_base_end = (3 * base_length, base_y)  # End of third triangle base
    
        # Peak points (above their respective bases)
        left_peak = (base_length/2, height_left)  # Peak above first triangle
        center_peak = (base_length + base_length/2, height_center)  # Peak above second triangle
        right_peak = (2*base_length + base_length/2, height_right)  # Peak above third triangle
    
        # Create the 2D profile: 
        # Start at left base, go to left peak, then to center of first/base of second,
        # then to center peak, then to center of second/base of third,
        # then to right peak, then back to start
        profile = (cq.Sketch()
                  .segment(left_base_start, left_peak)
                  .segment(left_peak, left_base_end)  # Base of first triangle
                  .segment(left_base_end, center_peak)  # To peak of center triangle
                  .segment(center_peak, center_base_end)  # Base of center triangle
                  .segment(center_base_end, right_peak)  # To peak of right triangle
                  .segment(right_peak, right_base_end)  # Base of right triangle
                  .segment(right_base_end, left_base_start)  # Close the shape
                  .assemble())
    
        # Extrude the profile to create the 3D object
        result = cq.Workplane("XY").placeSketch(profile).extrude(10)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00671898/gpt_generated.stl')
