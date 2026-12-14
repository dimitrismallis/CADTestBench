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
        # Define parameters for first trapezoid
        base1 = 1.11043
        top1 = 0.55953
        height1 = 0.625913
        width1 = 1.0011  # This is the extrusion depth
    
        # Define parameters for second trapezoid
        base2 = 1.27908
        top2 = 0.619642
        height2 = 0.75
        width2 = 0.201835  # This is the extrusion depth (much smaller)
    
        # Calculate trapezoid points for first prism (right trapezoid)
        # Creating a right trapezoid with the left side vertical
        half_diff1 = (base1 - top1) / 2
        # Points: bottom-left, bottom-right, top-right, top-left
        points1 = [
            (0, 0),
            (base1, 0),
            (base1 - half_diff1, height1),
            (half_diff1, height1)
        ]
    
        # Create first trapezoidal prism using fluent API
        prism1 = (cq.Workplane("XY")
                  .polyline(points1)
                  .close()
                  .extrude(width1))
    
        # Calculate trapezoid points for second prism
        half_diff2 = (base2 - top2) / 2
        points2 = [
            (0, 0),
            (base2, 0),
            (base2 - half_diff2, height2),
            (half_diff2, height2)
        ]
    
        # Create second trapezoidal prism
        prism2 = (cq.Workplane("XY")
                  .polyline(points2)
                  .close()
                  .extrude(width2))
    
        # Position second trapezoid to attach to the +Y face (side) of the first
        # First rotate it to align properly - 90 degrees around Y axis
        prism2 = prism2.rotate((0, 0, 0), (0, 1, 0), -90)
    
        # Translate to position:
        # - Align at the same X position (center alignment)
        # - Place at the end of the first prism in Y direction
        # - Align at the same Z position (bottom alignment would be better)
        x_center1 = base1 / 2
        x_center2 = base2 / 2
        y_pos = width1  # Place at the end of first prism's extrusion
        z_bottom_align = 0  # Align bottoms
    
        prism2 = prism2.translate((x_center1 - x_center2, y_pos, z_bottom_align))
    
        # Combine both prisms
        result = prism1.union(prism2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00523882/gpt_generated.stl')
