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
        # Points for the 'h' shape polyline (in meters, will convert to mm)
        points = [
            (-0.05430806, 0.05735744),
            (-0.05430806, -0.05851911),
            (-0.04704762, -0.05851911),
            (-0.0383351, -0.00217813),
            (0.00232334, -0.00217813),
            (0.0116167, -0.06200412),
            (0.01742505, -0.06200412),
            (0.01452087, 0.01030982),
            (-0.02875133, 0.01030982),
            (-0.0450147, 0.05735744),
            (-0.05430806, 0.05735744)
        ]
        # Convert points from meters to mm
        points_mm = [(x*1000, y*1000) for x, y in points]
    
        # Extrude height in meters to mm
        extrude_height = 0.1016 * 1000  # 101.6 mm
    
        # Create the closed polyline and extrude
        wp = (
            cq.Workplane("XY")
            .polyline(points_mm)
            .close()
            .extrude(extrude_height)
        )
    
        # Scale the solid using the underlying shape (uniform scale)
        scale_factor = 7.38186180173805
        scaled_shape = wp.val().scale(scale_factor)
        scaled = cq.Workplane("XY").newObject([scaled_shape])
    
        # Rotate: first -90 deg about X, then -90 deg about Z
        rotated = (
            scaled
            .rotate((0,0,0), (1,0,0), -90)
            .rotate((0,0,0), (0,0,1), -90)
        )
    
        return rotated
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00037135/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00037135/gpt_generated.step')
