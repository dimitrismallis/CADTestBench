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
        # Define the polyline points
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
    
        # Create the workplane and draw the polyline
        # Start from the first point, draw lines to each subsequent point, then close
        wp = cq.Workplane("XY")
    
        # Move to the first point and create the polyline
        wp = wp.moveTo(points[0][0], points[0][1])
        for pt in points[1:]:
            wp = wp.lineTo(pt[0], pt[1])
    
        # Close the wire to form a loop
        wp = wp.close()
    
        # Extrude along Z-axis by 0.1016 meters
        extrusion_height = 0.1016
        wp = wp.extrude(extrusion_height)
    
        # Get the solid and apply transformations
        # Scale by factor 7.38186180173805
        scale_factor = 7.38186180173805
    
        # Apply scaling using the CadQuery translate/scale approach
        # We need to use the underlying shape for scaling
        shape = wp.val()
    
        # Scale the shape
        scaled_shape = shape.scale(scale_factor)
    
        # Create a new workplane with the scaled shape
        result = cq.Workplane("XY").add(scaled_shape)
    
        # Rotate -90 degrees around X-axis
        result = result.rotate((0, 0, 0), (1, 0, 0), -90)
    
        # Rotate -90 degrees around Z-axis
        result = result.rotate((0, 0, 0), (0, 0, 1), -90)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00037135/gpt_generated.stl')
