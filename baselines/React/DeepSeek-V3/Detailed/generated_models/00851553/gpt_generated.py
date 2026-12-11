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
        # Dimensions
        top_length = 1.05974
        top_width = 0.362338
        top_depth = top_width
        inner_length = 0.954546
        inner_width = 0.261039
        inner_depth = 0.314632
        leg_length = 0.041039
        leg_width = 0.136796
        leg_height = 0.314632
        rod_diameter = 0.108522
    
        # Create top surface
        workbench = (
            cq.Workplane("XY")
            .rect(top_length, top_width)
            .extrude(top_depth)
        )
    
        # Cut out inner rectangle
        workbench = (
            workbench.faces(">Z")
            .workplane()
            .rect(inner_length, inner_width)
            .cutBlind(-inner_depth)
        )
    
        # Add left leg
        left_leg = (
            workbench.faces("<Z")
            .workplane(centerOption="CenterOfMass")
            .transformed(offset=(-(top_length/2 - leg_length/2), 0, -leg_height/2))
            .rect(leg_length, leg_width)
            .extrude(leg_height)
        )
    
        # Add right leg
        right_leg = (
            workbench.faces("<Z")
            .workplane(centerOption="CenterOfMass")
            .transformed(offset=(top_length/2 - leg_length/2, 0, -leg_height/2))
            .rect(leg_length, leg_width)
            .extrude(leg_height)
        )
    
        # Add connecting rod
        rod_length = top_length - leg_length  # Distance between inner edges of legs
        rod = (
            workbench.faces("<Z")
            .workplane(centerOption="CenterOfMass")
            .transformed(offset=(0, 0, -leg_height + rod_diameter/2))
            .circle(rod_diameter/2)
            .extrude(rod_length/2, both=True)  # Extrude half in each direction
        )
    
        # Combine all parts
        final_result = workbench.union(left_leg).union(right_leg).union(rod)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00851553/gpt_generated.stl')
