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
        # --- Parameters ---
        tag_width = 30.0
        tag_height = 50.0
        tag_thickness = 2.5
        top_radius = 8.0         # radius for top corners
        hole_diameter = 6.0
        hole_offset = 7.0        # distance from top edge to hole center
    
        # --- Sketch tag profile with rounded top corners ---
        w = tag_width
        h = tag_height
        r = top_radius
    
        # Start at bottom left, go counterclockwise
        tag_profile = (
            cq.Workplane("XY")
            .moveTo(-w/2, -h/2)
            .lineTo(w/2, -h/2)
            .lineTo(w/2, h/2 - r)
            .threePointArc((w/2, h/2), (w/2 - r, h/2))
            .lineTo(-w/2 + r, h/2)
            .threePointArc((-w/2, h/2), (-w/2, h/2 - r))
            .lineTo(-w/2, -h/2)
            .close()
        )
    
        # --- Extrude to thickness ---
        tag_solid = tag_profile.extrude(tag_thickness)
    
        # --- Add circular hole near top center ---
        # The top face is at Z=tag_thickness, so we work on that face
        tag_with_hole = (
            tag_solid
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, -hole_offset)
            .hole(hole_diameter)
        )
    
        return tag_with_hole
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670266/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670266/gpt_generated.step')
