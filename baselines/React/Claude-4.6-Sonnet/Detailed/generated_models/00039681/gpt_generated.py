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
        # Pipe parameters
        outer_diameter = 1.0  # outer diameter for both sections
        outer_radius = outer_diameter / 2
    
        # First section (smaller hole)
        inner_diameter_1 = 0.332143
        inner_radius_1 = inner_diameter_1 / 2
        height_1 = 0.242143
    
        # Second section (larger hole)
        inner_diameter_2 = 0.728571
        inner_radius_2 = inner_diameter_2 / 2
        height_2 = 0.321568
    
        # Create first pipe section (annular cross-section with smaller hole)
        # Outer circle minus inner circle, extruded
        section1 = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .circle(inner_radius_1)
            .extrude(height_1)
        )
    
        # Create second pipe section on top of the first
        section2 = (
            section1
            .faces(">Z")
            .workplane()
            .circle(outer_radius)
            .circle(inner_radius_2)
            .extrude(height_2)
        )
    
        return section2
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00039681/gpt_generated.stl')
