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
        # Create a ring by revolving a circle around the Z-axis
        # Major radius (center to tube center) = 10mm
        # Minor radius (tube thickness) = 2mm
        ring = (
            cq.Workplane("XZ")  # Work in XZ plane to create profile
            .moveTo(10, 0)      # Move to major radius position
            .circle(2)          # Create circle with minor radius
            .revolve(360, (0,0,0), (0,0,1))  # Revolve around Z-axis
        )
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00005358/gpt_generated.stl')
