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
        # Parameters for the profile
        base_y = 0
        base_length = 60  # total base length
        center_base = 20  # base of center triangle
        side_base = (base_length - center_base) / 2  # base of each side triangle
    
        # Heights
        center_height = 35
        left_height = 25
        right_height = 28
    
        # Base points (from left to right)
        p0 = (0, base_y)  # leftmost base
        p1 = (side_base, base_y)  # left-center base
        p2 = (side_base + center_base, base_y)  # right-center base
        p3 = (base_length, base_y)  # rightmost base
    
        # Peaks
        # Center triangle is equilateral, so its peak is centered between p1 and p2
        center_peak_x = (p1[0] + p2[0]) / 2
        center_peak = (center_peak_x, base_y + center_height)
    
        # Left triangle: acute-angled scalene, peak left of center triangle
        left_peak_x = (p0[0] + p1[0]) / 2 - 2  # slightly left for asymmetry
        left_peak = (left_peak_x, base_y + left_height)
    
        # Right triangle: acute-angled scalene, peak right of center triangle
        right_peak_x = (p2[0] + p3[0]) / 2 + 3  # slightly right for asymmetry
        right_peak = (right_peak_x, base_y + right_height)
    
        # Draw the outline: left base -> left peak -> left-center base -> center peak -> right-center base -> right peak -> right base -> close
        profile_pts = [
            p0, left_peak, p1, center_peak, p2, right_peak, p3
        ]
    
        # Close the profile by returning to p0
        profile_pts.append(p0)
    
        # Create the 2D profile
        wp = cq.Workplane("XY")
        profile = wp.moveTo(*profile_pts[0])
        for pt in profile_pts[1:]:
            profile = profile.lineTo(*pt)
        profile = profile.close()
    
        # Extrude the profile to make a 3D object
        thickness = 12
        result = profile.extrude(thickness)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00671898/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00671898/gpt_generated.step')
