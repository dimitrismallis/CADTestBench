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
        hex_diameter = 12  # across flats, mm
        head_height = 5    # mm
        shaft_diameter = 6 # mm
        shaft_length = 20  # mm
    
        # Hexagonal head
        result = (
            cq.Workplane("XY")
            .polygon(6, hex_diameter)
            .extrude(head_height)
        )
    
        # Shaft (cylinder), extruded from top face of hex head
        result = (
            result
            .faces(">Z").workplane()
            .circle(shaft_diameter / 2)
            .extrude(shaft_length)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00689964/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00689964/gpt_generated.step')
