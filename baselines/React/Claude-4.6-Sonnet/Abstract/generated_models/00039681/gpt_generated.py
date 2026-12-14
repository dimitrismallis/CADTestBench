import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        outer_radius = 20.0       # outer radius for both sections (40mm OD)
        small_inner_radius = 10.0 # smaller hole radius (~2/3 of larger)
        large_inner_radius = 15.0 # larger hole radius
        section_height = 20.0     # height of each pipe section
    
        # First section: pipe with smaller hole diameter
        # Cross-section is an annular ring (outer circle minus inner circle)
        first_section = (
            cq.Workplane("XY")
            .circle(outer_radius)       # outer circle
            .circle(small_inner_radius) # inner circle (hole) - creates annular ring
            .extrude(section_height)
        )
    
        # Second section: pipe with larger hole diameter
        # Start at the top face of the first section
        second_section = (
            first_section
            .faces(">Z")
            .workplane()
            .circle(outer_radius)       # outer circle
            .circle(large_inner_radius) # inner circle (larger hole)
            .extrude(section_height)
        )
    
        return second_section
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00039681/gpt_generated.stl')
