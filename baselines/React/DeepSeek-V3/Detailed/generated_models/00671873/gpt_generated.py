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
        # Create side profile as a sketch with two rectangles
        profile = (
            cq.Workplane("XZ")  # Using XZ plane for side profile
            .rect(0.75, 0.284211)  # Base rectangle (length, height)
            .rect(0.347368, 0.135789)  # Top rectangle (length, height)
            .translate((0, 0.284211 + 0.135789/2, 0))  # Position top rectangle exactly on top of base
        )
    
        # Extrude the profile along Y-axis to create the 3D pedestal
        pedestal = (
            profile.extrude(0.658737)  # Extrude by width dimension
            .edges("|Y").fillet(0.01)  # Add small fillet to vertical edges
        )
        return pedestal
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00671873/gpt_generated.stl')
