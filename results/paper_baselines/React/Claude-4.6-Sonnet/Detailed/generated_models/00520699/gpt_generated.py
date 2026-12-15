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
        cyl_diameter = 0.15
        cyl_radius = cyl_diameter / 2  # 0.075
        cyl_height = 0.0375
    
        rect_length = 0.691425
        rect_width = 0.093715
        rect_height = 0.02625
    
        # Create the cylinder (bulb of thermometer) centered at origin on XY plane
        cylinder = cq.Workplane("XY").circle(cyl_radius).extrude(cyl_height)
    
        # Create the rectangle (stem of thermometer)
        # Position it so its left edge starts at the right edge of the circle
        # Center of rectangle in X: cyl_radius + rect_length/2
        rect_center_x = cyl_radius + rect_length / 2
        rect_center_y = 0.0
    
        # The rectangle is centered in Y at 0, and its height is less than cylinder
        # Position it at the same Z base (0), height = rect_height
        rectangle = (
            cq.Workplane("XY")
            .center(rect_center_x, rect_center_y)
            .rect(rect_length, rect_width)
            .extrude(rect_height)
        )
    
        # Combine cylinder and rectangle
        thermometer = cylinder.union(rectangle)
    
        # Rotate the entire assembly 90 degrees around Y axis to make it vertical
        # This will make the long axis point upward (Z direction)
        thermometer = thermometer.rotate((0, 0, 0), (0, 1, 0), 90)
    
        return thermometer
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00520699/gpt_generated.stl')
