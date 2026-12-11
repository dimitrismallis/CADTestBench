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
        outer_diameter = 20.0
        small_hole_diameter = 10.0
        large_hole_diameter = 15.0  # 1.5 times the small hole diameter
        section_length = 20.0
    
        # Create first section with smaller hole
        first_section = (
            cq.Workplane("XY")
            .circle(outer_diameter/2)
            .circle(small_hole_diameter/2)
            .extrude(section_length)
        )
    
        # Create second section with larger hole, starting from end of first section
        second_section = (
            first_section.faces(">Z")  # Select top face of first section
            .workplane()               # Create workplane on that face
            .circle(outer_diameter/2)  # Outer circle (same as first section)
            .circle(large_hole_diameter/2)  # Inner circle (larger hole)
            .extrude(section_length)
        )
    
        return second_section
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00039681/gpt_generated.stl')
