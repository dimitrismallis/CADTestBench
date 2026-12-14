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
        # Define the points for the 'h' shape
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
            (-0.05430806, 0.05735744)  # Closing point (same as first point)
        ]
    
        # Create the bench profile
        bench = (
            cq.Workplane("XY")
            .polyline(points)  # Connect all points
            .close()  # Close the loop
            .extrude(0.1016)  # Extrude to 0.1016 meters (101.6mm)
        )
    
        # Scale the shape
        scaled_bench = bench.val().scale(7.38186180173805)
    
        # Convert back to Workplane and apply rotations
        final_bench = (
            cq.Workplane("XY")
            .newObject([scaled_bench])
            .rotate((0, 0, 0), (1, 0, 0), -90)  # Rotate -90° around X-axis
            .rotate((0, 0, 0), (0, 0, 1), -90)  # Rotate -90° around Z-axis
        )
    
        return final_bench
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00037135/gpt_generated.stl')
