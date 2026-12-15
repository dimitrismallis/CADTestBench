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
        first_section_height = 0.242143
        second_section_height = 0.321568
    
        # Hole diameters
        small_hole_diameter = 0.332143
        large_hole_diameter = 0.728571
    
        # Define outer diameter (making it larger than the largest hole)
        outer_diameter = 1.0
    
        # Create the first section (bottom) with smaller hole
        first_section = (
            cq.Workplane("XY")
            .circle(outer_diameter/2)
            .circle(small_hole_diameter/2)
            .extrude(first_section_height)
        )
    
        # Add the second section (top) with larger hole directly on top of the first
        pipe = (
            first_section
            .faces(">Z")
            .workplane()
            .circle(outer_diameter/2)
            .circle(large_hole_diameter/2)
            .extrude(second_section_height)
        )
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00039681/gpt_generated.stl')
