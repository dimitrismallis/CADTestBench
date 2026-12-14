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
        circle_radius = 5.0
        rect_width = 1.0
        rect_height = 7.0  # 7 times width
        hole_radius = 0.5
        extrude_depth = 2.0
    
        # Create the base profile (circle + rectangle)
        profile = (
            cq.Workplane("XY")
            .circle(circle_radius)
            .moveTo(circle_radius, -rect_width/2)  # Start at bottom left of rectangle
            .hLine(rect_width)  # Draw rectangle to right
            .vLine(rect_height)  # Up
            .hLine(-rect_width)  # Left
            .vLine(-rect_height)  # Down (back to start)
            .close()  # Ensure wire is closed
        )
    
        # Extrude the profile to create 3D object
        thermometer = profile.extrude(extrude_depth)
    
        # Add small hole near top of rectangle
        thermometer = (
            thermometer
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .moveTo(circle_radius + rect_width/2, rect_height - 1.5)  # Position hole
            .circle(hole_radius)  # Create hole profile
            .cutThruAll()  # Cut through entire object
        )
    
        return thermometer
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00998074/gpt_generated.stl')
