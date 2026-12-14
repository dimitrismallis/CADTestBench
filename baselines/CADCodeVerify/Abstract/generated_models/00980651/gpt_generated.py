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
        hex_flat = 20  # flat-to-flat distance of hexagon
        hex_height = 10  # extrusion height of hexagon
        cyl_reduction = 2  # how much smaller the cylinder diameter is than the hexagon flat-to-flat
        cyl_height = hex_height / 2  # cylinder height
    
        # Calculate hexagon circumscribed circle radius
        hex_radius = hex_flat / 2
    
        # Create hexagon base
        hexagon = (
            cq.Workplane("XY")
            .polygon(6, hex_flat)
            .extrude(hex_height)
        )
    
        # Cylinder diameter slightly smaller than hexagon
        cyl_diameter = hex_flat - cyl_reduction
    
        # Place cylinder on top of hexagon and extrude
        cylinder = (
            cq.Workplane("XY", origin=(0, 0, hex_height))
            .circle(cyl_diameter / 2)
            .extrude(cyl_height)
        )
    
        # Combine both
        result = hexagon.union(cylinder)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00980651/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00980651/gpt_generated.step')
