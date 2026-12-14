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
        # Plate dimensions
        plate_length = 0.03547
        plate_width = 1.27689
        plate_height = 0.14188
    
        # Hole dimensions
        hole_length = 0.03547
        hole_width = 0.5677508
        hole_height = 0.094585  # depth of cut
    
        # Padding between holes
        hole_padding = 0.047292
    
        # Calculate y positions for holes (symmetric about y=0)
        # Total space taken by holes and padding
        total_holes_and_padding = 2 * hole_width + hole_padding
        # The holes must not touch the edges, so calculate edge clearance
        edge_clearance = (plate_width - total_holes_and_padding) / 2
    
        # y centers of the holes
        y1 = -(hole_width / 2 + hole_padding / 2)
        y2 = +(hole_width / 2 + hole_padding / 2)
    
        # Both holes are centered in x (since hole_length == plate_length)
        x_center = 0
    
        # The holes should not go all the way through, so we cut to hole_height
        # Center the plate at origin, then translate as requested
        plate = (
            cq.Workplane("XY")
            .box(plate_length, plate_width, plate_height, centered=True)
        )
    
        # Cut the two holes
        holes = (
            cq.Workplane("XY")
            .pushPoints([(x_center, y1), (x_center, y2)])
            .rect(hole_length, hole_width)
            .extrude(-hole_height)
        )
    
        # Subtract holes from plate
        plate_with_holes = plate.cut(holes)
    
        # Translate: offset in y by 0.111555, and center in z
        # Since the plate is already centered in z, no further z translation is needed
        final = plate_with_holes.translate((0, 0.111555, 0))
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00521437/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00521437/gpt_generated.step')
