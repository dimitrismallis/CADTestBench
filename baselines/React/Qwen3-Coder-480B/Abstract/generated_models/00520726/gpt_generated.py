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
        # Define parameters
        base_side = 8.0  # mm (standard Lego brick dimension)
        total_height = 16.0  # Almost twice the side length
        wall_thickness = 1.5  # mm
        floor_thickness = 1.5  # mm thickness for the floor
        stud_diameter = 4.8  # mm (standard Lego stud diameter)
        stud_height = total_height / 7.0  # About 1/7th of total height (~2.3mm)
    
        # Step 1: Create outer shell
        outer = cq.Workplane("XY").rect(base_side, base_side).extrude(total_height)
    
        # Step 2: Create inner volume to hollow out (leaving walls and floor)
        inner_width = base_side - 2 * wall_thickness
        inner_height = total_height - floor_thickness  # Leave floor intact
    
        inner_volume = (
            cq.Workplane("XY")
            .rect(inner_width, inner_width)
            .extrude(inner_height)
            .translate((0, 0, floor_thickness))  # Move up to leave floor
        )
    
        # Step 3: Hollow out the brick by subtracting inner volume
        hollow_brick = outer.cut(inner_volume)
    
        # Step 4: Add stud on top
        lego_brick = (
            hollow_brick
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .circle(stud_diameter/2)  # Create circle for stud
            .extrude(stud_height)  # Extrude stud
        )
    
        return lego_brick
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00520726/gpt_generated.stl')
