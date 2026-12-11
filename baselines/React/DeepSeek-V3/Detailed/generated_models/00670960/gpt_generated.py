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
        # Define dimensions
        plate_length = 0.75
        plate_width = 0.605769
        extrusion_height = 0.018035
    
        # Trapezium dimensions
        trapezium_base = 0.375  # 2/3 of plate_width
        trapezium_side = 0.028846
        trapezium_angle = 45  # degrees
    
        # Calculate trapezium top length using trigonometry
        top_length = trapezium_base - 2 * (trapezium_side * math.cos(math.radians(trapezium_angle)))
    
        # Create the base plate
        plate = cq.Workplane("XY").rect(plate_length, plate_width).extrude(extrusion_height)
    
        # Create and position the trapezium on the front face
        trapezium = (
            plate.faces("<Y")  # Select front face (negative Y)
            .workplane(centerOption="CenterOfMass")
            .transformed(offset=(plate_width/4, 0, 0))  # Offset right from center
            .moveTo(0, 0)
            .hLine(-trapezium_base/2)  # Left half of base
            .line(-trapezium_side*math.cos(math.radians(trapezium_angle)), 
                  trapezium_side*math.sin(math.radians(trapezium_angle)))  # Left angled side
            .hLine(top_length)  # Top side
            .line(trapezium_side*math.cos(math.radians(trapezium_angle)), 
                  trapezium_side*math.sin(math.radians(trapezium_angle)))  # Right angled side
            .close()  # Complete the trapezium
            .extrude(extrusion_height)  # Extrude outward from face
        )
    
        # Combine plate and trapezium
        result = plate.union(trapezium)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670960/gpt_generated.stl')
