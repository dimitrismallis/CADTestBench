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
        pipe_length = 50  # Total length of pipe
        pipe_outer_diameter = 20  # Outer diameter of pipe
        small_hole_diameter = 6  # Smaller hole diameter
        large_hole_diameter = small_hole_diameter * 1.5  # Larger hole diameter (2/3 ratio)
        section_length = pipe_length / 2  # Length of each section
        transition_length = 5  # Length of transition section
    
        # Create first section with smaller hole
        pipe = (
            cq.Workplane("XY")
            .circle(pipe_outer_diameter/2)
            .circle(small_hole_diameter/2)
            .extrude(section_length)
        )
    
        # Create transition section - simple cylinder with average diameter
        transition_diameter = (small_hole_diameter + large_hole_diameter)/2
        transition = (
            cq.Workplane("XY")
            .workplane(offset=section_length)
            .circle(pipe_outer_diameter/2)
            .circle(transition_diameter/2)
            .extrude(transition_length)
        )
    
        # Create second section with larger hole
        second_section = (
            cq.Workplane("XY")
            .workplane(offset=section_length + transition_length)
            .circle(pipe_outer_diameter/2)
            .circle(large_hole_diameter/2)
            .extrude(section_length - transition_length)
        )
    
        # Combine all parts
        pipe = pipe.union(transition).union(second_section)
    
        # Add chamfers to the ends
        pipe = (
            pipe.faces(">Z or <Z")
            .edges("not(|Z)")
            .chamfer(0.5)
        )
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00039681/gpt_generated.stl')
