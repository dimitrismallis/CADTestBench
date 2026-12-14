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
        height = 0.26068          # height of the ring (along y-axis extrusion direction)
        outer_diameter = 1.5      # outer diameter
        reduction = 0.013033      # reduction from both sides
        inner_diameter = outer_diameter - 2 * reduction  # = 1.473934
    
        outer_radius = outer_diameter / 2   # 0.75
        inner_radius = inner_diameter / 2   # 0.736967
    
        # Create the ring profile on the XZ plane (annulus cross-section)
        # The ring will be extruded along the Y-axis
        # We create the profile as an annulus on the XZ plane
    
        # Create outer circle minus inner circle on XZ plane
        ring = (
            cq.Workplane("XZ")
            .circle(outer_radius)
            .circle(inner_radius)
            .extrude(height)
        )
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670279/gpt_generated.stl')
