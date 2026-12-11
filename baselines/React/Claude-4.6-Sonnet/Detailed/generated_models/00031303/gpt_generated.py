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
        rect_width = 0.75
        rect_height = 0.75
        semi_radius = 0.75 / 2  # 0.375
        extrude_height = 0.16071
        cutout_diameter = 0.267857
        cutout_radius = cutout_diameter / 2
    
        # Build the U-shaped profile:
        # Rectangle from (-0.375, 0) to (0.375, 0.75)
        # Semi-circle at bottom centered at (0, 0) with radius 0.375, extending downward
    
        # Draw the profile as a closed wire:
        # Start at bottom-left corner of rectangle (-0.375, 0)
        # Go up the left side to top-left (−0.375, 0.75)
        # Go right to top-right (0.375, 0.75)
        # Go down to bottom-right (0.375, 0)
        # Semi-circle arc from (0.375, 0) around bottom to (-0.375, 0)
        # The arc goes through (0, -0.375) at the bottom
    
        profile = (
            cq.Workplane("XY")
            .moveTo(-semi_radius, 0)
            .lineTo(-semi_radius, rect_height)
            .lineTo(semi_radius, rect_height)
            .lineTo(semi_radius, 0)
            .threePointArc((0, -semi_radius), (-semi_radius, 0))
            .close()
        )
    
        # Extrude the profile
        tag = profile.extrude(extrude_height)
    
        # Add circular cutout at center of semi-circle (0, -semi_radius/2... 
        # Actually center of the semi-circle arc is at (0, 0))
        # The center of the semi-circle is at (0, 0) in XY plane
        # Make the cutout through the full height
        tag = (
            tag
            .faces(">Z")
            .workplane()
            .moveTo(0, 0)
            .circle(cutout_radius)
            .cutBlind(extrude_height)
        )
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00031303/gpt_generated.stl')
