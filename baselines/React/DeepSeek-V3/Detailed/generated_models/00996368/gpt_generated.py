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
        # Rectangle dimensions
        rect_width = 0.399631
        rect_height = 0.091591
    
        # Semi-hexagon parameters
        hex_length = rect_width * 2/3
        hex_width = 0.188808
    
        # Create the base rectangle
        base = cq.Workplane("XY").rect(rect_width, rect_height)
    
        # Create semi-hexagon by making a full hexagon and cutting it
        hex_radius = hex_width / 2
        hexagon = cq.Workplane("XY").polygon(6, hex_radius*2)
    
        # Create a box to use as a cutting tool for the semi-hexagon
        cutter = cq.Workplane("XY").box(hex_width*2, hex_width*2, 1, centered=(False, True, True))
    
        # Cut the hexagon to make a semi-hexagon
        semi_hex = hexagon.cut(cutter)
    
        # Position semi-hexagon at the end of rectangle
        combined = (
            base
            .union(semi_hex.translate((hex_length/2 - rect_width/2, 0, 0)))
        )
    
        # Extrude the combined shape
        extruded = combined.extrude(0.133054)
    
        return extruded
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00996368/gpt_generated.stl')
