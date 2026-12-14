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
        height = 0.00656          # height of the ring (along x-axis)
        outer_diameter = 1.5      # outer diameter
        outer_radius = outer_diameter / 2.0  # 0.75
    
        # Inner diameter = outer_diameter - 2 * 0.203459
        inner_diameter = outer_diameter - 2 * 0.203459  # 1.5 - 0.406918 = 1.093082
        inner_radius = inner_diameter / 2.0  # 0.546541
    
        # Create the ring on the YZ plane (so extrusion goes along X-axis)
        # The ring profile is an annulus: outer circle minus inner circle
        # We extrude along X-axis with the ring centered at x=0
        # So we start at x = -height/2 and extrude to x = +height/2
    
        ring = (
            cq.Workplane("YZ")
            .workplane(offset=-height / 2.0)  # start at -height/2 so center is at x=0
            .circle(outer_radius)
            .circle(inner_radius)
            .extrude(height)
        )
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00680715/gpt_generated.stl')
