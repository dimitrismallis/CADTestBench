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
        # Main dimensions
        main_length = 0.636792
        main_width = 0.56638
        tab_length = 0.636792 + 0.113207 * 2
        tab_width = 0.141509
        height = 0.099057
        hole_diameter = 0.318396
    
        # Create main rectangle and tabs as a single wire
        puzzle = (
            cq.Workplane("XY")
            # Main rectangle
            .rect(main_length, main_width)
            # Left tab
            .moveTo(-main_length/2, 0)
            .hLine(-tab_width/2)
            .vLine(tab_length/2)
            .hLine(tab_width)
            .vLine(-tab_length)
            .hLine(-tab_width)
            .close()
            # Right tab
            .moveTo(main_length/2, 0)
            .hLine(tab_width/2)
            .vLine(tab_length/2)
            .hLine(-tab_width)
            .vLine(-tab_length)
            .hLine(tab_width)
            .close()
        )
    
        # Extrude and add hole
        result = (
            puzzle
            .extrude(height)
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997071/gpt_generated.stl')
