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
        table_length = 120.0   # length of the tabletop
        table_width = 60.0     # width of the tabletop
        table_thickness = 8.0  # thickness of the tabletop
    
        leg_length = 20.0      # length of each leg (along table length axis)
        leg_width = 60.0       # width of each leg (same as table width)
        leg_height = 40.0      # height of each leg (protrusion downward)
    
        # Offset from the end of the table to place the legs
        leg_offset = (table_length / 2) - (leg_length / 2)
    
        # Start with the tabletop (flat rectangle)
        result = (
            cq.Workplane("XY")
            .rect(table_length, table_width)
            .extrude(table_thickness)
        )
    
        # Add left leg (at -X end), protruding downward from the bottom face
        # The tabletop bottom is at Z=0, top is at Z=table_thickness
        # Legs protrude downward from Z=0
        left_leg = (
            cq.Workplane("XY")
            .center(-leg_offset, 0)
            .rect(leg_length, leg_width)
            .extrude(leg_height)
            .translate((0, 0, -leg_height))
        )
    
        right_leg = (
            cq.Workplane("XY")
            .center(leg_offset, 0)
            .rect(leg_length, leg_width)
            .extrude(leg_height)
            .translate((0, 0, -leg_height))
        )
    
        # Combine all parts
        result = result.union(left_leg).union(right_leg)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997677/gpt_generated.stl')
