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
        hex_side = 0.61859
        hex_n = 6
        hex_height = 0.214286
        shaft_diam = 0.321427
        shaft_height = 0.75025
    
        # Calculate hexagon diameter (distance across flats)
        # For a regular hexagon, diameter across flats = 2 * side * cos(pi/6) = side * sqrt(3)
        hex_diameter = hex_side * 2 / math.sqrt(3) * math.sqrt(3)  # Actually, polygon() uses circumscribed diameter
        # But .polygon(n, d) uses diameter across points (circumscribed circle), so:
        hex_circ_diameter = 2 * hex_side / math.sin(math.pi / hex_n)
    
        # Create hex head
        result = (
            cq.Workplane("XY")
            .polygon(hex_n, hex_circ_diameter)
            .extrude(hex_height)
        )
    
        # Create shaft (bolt) starting from the same base
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="ProjectedOrigin")
            .circle(shaft_diam / 2)
            .extrude(shaft_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00689964/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00689964/gpt_generated.step')
