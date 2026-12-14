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
        # Parameters for the first (main) trapezoid
        base1 = 30    # bottom width
        base2 = 20    # top width
        height1 = 20  # height of trapezoid
        extrude1 = 15 # extrusion thickness
    
        # Parameters for the second (attached) trapezoid
        base1_2 = base1 + 6    # bottom width (slightly larger)
        base2_2 = base2 + 6    # top width (slightly larger)
        height2 = height1 + 4  # height of trapezoid (slightly larger)
        extrude2 = 4           # much less extrusion
    
        # Helper function to create a right trapezoid profile
        def right_trapezoid_points(bottom, top, height):
            # Right trapezoid: right side vertical
            # Bottom left at (-(bottom/2), 0)
            # Bottom right at (bottom/2, 0)
            # Top right at (bottom/2, height)
            # Top left at (-(bottom/2)+(bottom-top), height)
            dx = (bottom - top)
            return [
                (-bottom/2, 0),
                (bottom/2, 0),
                (bottom/2, height),
                (-bottom/2 + dx, height)
            ]
    
        # Create the first right trapezoid (main body)
        main = (
            cq.Workplane("XY")
            .polyline(right_trapezoid_points(base1, base2, height1))
            .close()
            .extrude(extrude1)
        )
    
        # Calculate Y offset to align the bottoms of the two trapezoids
        y_offset = (height2 - height1) / 2
    
        # Create the second right trapezoid (slightly larger, thinner)
        attached = (
            cq.Workplane("XY")
            .workplane(offset=extrude1)  # move to top of main
            .center(0, y_offset)         # shift so bottoms align
            .polyline(right_trapezoid_points(base1_2, base2_2, height2))
            .close()
            .extrude(extrude2)
        )
    
        # Combine both solids
        result = main.union(attached)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00523882/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00523882/gpt_generated.step')
