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
        col_height = 20
        col_width = 4
        horiz_width = 2
        horiz_length = 20
        table_depth = 10
        hole_radius = 2
    
        # The "U" shape: columns at each end, horizontal section at the top
        # We'll sketch on XY, then extrude in Z
        # The U will be centered at (0,0)
        total_width = 2 * col_width + horiz_length
        total_height = col_height + horiz_width
    
        # Start at bottom left of left column
        u_shape = (
            cq.Workplane("XY")
            .moveTo(-total_width/2, -total_height/2)
            .vLine(col_height)  # up left column
            .hLine(col_width)   # right across top of left column
            .vLine(horiz_width) # up to horizontal section
            .hLine(horiz_length) # right across horizontal section
            .vLine(-horiz_width) # down to top of right column
            .hLine(col_width)   # right across top of right column
            .vLine(-col_height) # down right column
            .hLine(-col_width)  # left across bottom of right column
            .vLine(col_height - horiz_width) # up inside right column
            .hLine(-(horiz_length)) # left across inside of horizontal section
            .vLine(-(col_height - horiz_width)) # down inside left column
            .hLine(-col_width) # left to starting point
            .close()
            .extrude(table_depth)
        )
    
        # Cut a hole at the center of the horizontal section (top face, which is at +Z)
        # The center of the horizontal section is at (0, total_height/2 - horiz_width/2)
        hole_center_y = total_height/2 - horiz_width/2
    
        result = (
            u_shape
            .faces(">Z")
            .workplane(centerOption="ProjectedOrigin")
            .center(0, hole_center_y)
            .hole(hole_radius * 2)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00996001/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00996001/gpt_generated.step')
