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
        block_length = 0.47368
        block_width = 0.31579
        block_height = 0.75
        hole_diameter = 0.196206
        hole_top_offset = 0.146132
        slit_width = 0.007895
    
        # Create base block
        block = cq.Workplane("XY").box(block_length, block_width, block_height)
    
        # Create and position the centered hole
        hole = (
            block.faces(">Z")
            .workplane(offset=-hole_top_offset)
            .circle(hole_diameter/2)
            .cutThruAll()
        )
    
        # Create the wire-cut slit extending to shorter edge (width side)
        # Position starts at hole edge and goes to block edge along width (Y-axis)
        slit_length = (block_width/2) - (hole_diameter/2)
        slit = (
            hole.faces(">Z")
            .workplane()
            .center(0, hole_diameter/2 + slit_length/2)  # Position between hole and edge
            .rect(slit_width, slit_length, centered=True)
            .cutThruAll()  # Cut through entire height
        )
    
        return slit
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00034100/gpt_generated.stl')
