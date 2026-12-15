import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters from the description
        outer_radius = 0.18
        wall_thickness = 0.0075  # from the rectangle width 0.0075
        inner_radius = outer_radius - wall_thickness  # = 0.1725
        height = 0.750037  # rectangle length = extrusion height
    
        # Minor sector angle - using 45 degrees as a "minor sector"
        # The description mentions a minor sector, which is < 180 degrees
        # Given the context, let's use 45 degrees
        sector_angle = 45  # degrees
    
        # Create the hollow cylinder sector using revolve
        # Draw a rectangle on the XZ plane (or equivalent) representing the cross-section
        # The rectangle spans from inner_radius to outer_radius in X, and 0 to height in Z
        # Then revolve around Z axis by sector_angle
    
        # Using XZ workplane: sketch x = world X, sketch y = world Z
        # Draw rectangle at x=[inner_radius, outer_radius], y=[0, height]
    
        # Create the profile: a rectangle in the XZ plane
        # moveTo inner_radius, 0 -> lineTo outer_radius, 0 -> lineTo outer_radius, height -> lineTo inner_radius, height -> close
    
        profile = (
            cq.Workplane("XZ")
            .moveTo(inner_radius, 0)
            .lineTo(outer_radius, 0)
            .lineTo(outer_radius, height)
            .lineTo(inner_radius, height)
            .close()
        )
    
        # Revolve around Z axis (which is the Y axis in XZ workplane context)
        # In CadQuery, revolve axis is defined by two points
        # Revolving around Z axis: axisStart=(0,0,0), axisEnd=(0,0,1)
        result = profile.revolve(sector_angle, (0, 0, 0), (0, 0, 1))
    
        # Apply translation: (0.180047, -0.375015, 0)
        result = result.translate((0.180047, -0.375015, 0))
    
        # Rotate 180 degrees around Z axis
        result = result.rotate((0.180047, -0.375015, 0), (0.180047, -0.375015, 1), 180)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00684841/gpt_generated.stl')
