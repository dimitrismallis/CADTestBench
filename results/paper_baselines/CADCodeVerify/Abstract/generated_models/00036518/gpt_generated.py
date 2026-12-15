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
        diameter = 20
        height = 2 * diameter  # 40
    
        # 1. Create the base cylinder
        cyl = cq.Workplane("XY").cylinder(height, diameter / 2)
    
        # 2. Slice the cylinder in half at an angle
        # We'll use a large box, rotated, to cut away half at an angle
        # Let's use a 45 degree angle for the slice
        angle = 45  # degrees
    
        # The box must be large enough to cut the cylinder
        box_size = diameter * 2
        box_height = height * 2
    
        # Create the angled cutting box
        # Place the box so that its bottom is at the base of the cylinder, then rotate about the X axis
        angled_box = (
            cq.Workplane("XY")
            .box(box_size, box_size, box_height, centered=True)
            .translate((0, 0, box_height / 2))  # move base of box to Z=0
            .rotate((0, 0, 0), (1, 0, 0), angle)
        )
    
        # Cut the angled box from the cylinder to slice it
        sliced = cyl.cut(angled_box)
    
        # 3. Remove 1/3rd of the material (wedge cut)
        # We'll cut away a 120-degree wedge (1/3 of 360)
        # Create a wedge-shaped cut using a sector extruded through the cylinder
    
        # Make a 2D sector (pie slice) for the wedge
        sector_angle = 120  # degrees
        start_angle = -sector_angle / 2
        end_angle = sector_angle / 2
    
        # Create the sector as a wire
        sector = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(diameter * math.cos(math.radians(start_angle)), diameter * math.sin(math.radians(start_angle)))
            .radiusArc(
                (diameter * math.cos(math.radians(end_angle)), diameter * math.sin(math.radians(end_angle))),
                diameter
            )
            .lineTo(0, 0)
            .close()
        )
    
        # Extrude the sector through the sliced cylinder
        wedge = sector.extrude(height * 2, both=True)
    
        # Subtract the wedge from the sliced cylinder
        final_result = sliced.cut(wedge)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00036518/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00036518/gpt_generated.step')
