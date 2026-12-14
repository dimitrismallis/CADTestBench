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
        # Define dimensions
        length = 1.10769
        width = 0.474725
        height = 0.18989
    
        # Create base box with fillets
        base = (cq.Workplane("XY")
                .box(length, width, height)
                .edges("|Z").fillet(0.02))  # Add small fillets to vertical edges
    
        # Create main cylinder (diameter = length/2, height = width)
        cyl_diameter = length/2
        cyl_height = width
        cylinder = (cq.Workplane("XY")
                    .workplane(offset=height*0.7)  # Start higher to make protrusion more visible
                    .circle(cyl_diameter/2)
                    .extrude(cyl_height, combine=False)
                    .faces(">Z").fillet(0.01))  # Add fillet to top edge
    
        # Create connector box (same diameter, half height of cylinder)
        connector = (cq.Workplane("XY")
                     .workplane(offset=height*0.7 + cyl_height)
                     .box(cyl_diameter, cyl_diameter, cyl_height/2, 
                          centered=(True, True, False))
                     .edges("|Z").fillet(0.01))
    
        # Combine base, cylinder and connector
        main_part = base.union(cylinder).union(connector)
    
        # Create inner cylinder (subtractive)
        inner_cyl_diameter = 0.194358
        inner_cyl = (cq.Workplane("XY")
                     .workplane(offset=height*0.7)
                     .circle(inner_cyl_diameter/2)
                     .extrude(cyl_height + cyl_height/2 + 0.01, combine=False))  # Slightly longer to ensure clean cut
    
        # Create inner box (subtractive)
        inner_box = (cq.Workplane("XY")
                     .workplane(offset=height*0.7)
                     .box(inner_cyl_diameter, inner_cyl_diameter, 
                          cyl_height + cyl_height/2 + 0.01,
                          centered=(True, True, False))
                     )
    
        # Subtract inner shapes
        main_part = main_part.cut(inner_cyl).cut(inner_box)
    
        # Create arm using polyline with better positioning
        arm_points = [
            (0, 0.316484), 
            (-0.056, 0.483119), 
            (length/2, 0.613244), 
            (length/2, 0.434708)
        ]
    
        arm = (cq.Workplane("YZ")
               .polyline(arm_points)
               .close()
               .extrude(width)
               .rotate((0,0,0), (0,1,0), 90)
               .translate((0, -width/2, height*0.7))  # Better vertical alignment
               .edges("|X").fillet(0.01)  # Fillet edges
               )
    
        # Combine all parts
        final_result = main_part.union(arm)
    
        # Rotate for better viewing angle
        final_result = final_result.rotate((0,0,0), (1,0,0), 30)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00520638/gpt_generated.stl')
