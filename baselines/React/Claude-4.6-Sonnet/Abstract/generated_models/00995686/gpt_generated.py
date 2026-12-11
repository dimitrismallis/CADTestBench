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
        outer_radius = 30.0    # outer radius of the pipe
        inner_radius = 24.0    # inner radius (wall thickness = 6mm)
        height = 80.0          # height of the pipe
        sector_angle = 90.0    # degrees of the sector to cut out
        revolve_angle = 360.0 - sector_angle  # remaining angle = 270 degrees
    
        # Create the pipe cross-section as a 2D profile in the XZ plane
        # We'll sketch the annular cross-section and revolve it
    
        # The profile is a rectangle representing the pipe wall
        # in the XZ plane (X = radial direction, Z = height direction)
        # We revolve around the Z axis
    
        # Sketch the cross-section: a rectangle from inner_radius to outer_radius, height tall
        profile = (
            cq.Workplane("XZ")
            .moveTo(inner_radius, 0)
            .lineTo(outer_radius, 0)
            .lineTo(outer_radius, height)
            .lineTo(inner_radius, height)
            .close()
        )
    
        # Revolve around the Z axis by revolve_angle degrees
        # axisStart and axisEnd define the Z axis
        result = profile.revolve(
            revolve_angle,
            axisStart=(0, 0, 0),
            axisEnd=(0, 0, 1)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00995686/gpt_generated.stl')
