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
        # Parameters (mm)
        hex_flat_to_flat = 30.0     # across flats
        hex_height = 20.0
        cyl_radius = (hex_flat_to_flat / 2.0) * 0.9  # slightly smaller than inscribed circle radius
        cyl_height = hex_height / 2.0
    
        # Hexagon diameter for polygon() is circumcircle diameter.
        # Convert flat-to-flat (2*apothem) to circumradius: R = apothem / cos(pi/6)
        apothem = hex_flat_to_flat / 2.0
        circumradius = apothem / math.cos(math.pi / 6.0)
        hex_diameter = 2.0 * circumradius
    
        base = cq.Workplane("XY").polygon(6, hex_diameter).extrude(hex_height)
    
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00980651/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00980651/gpt_generated.step')
