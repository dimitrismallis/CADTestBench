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
        # Create the base shape with two overlapping circles
        result = (
            cq.Workplane("XY")
            .circle(10)  # First circle with radius 10mm
            .circle(10, (15, 0))  # Second overlapping circle offset by 15mm in X
            .extrude(10)  # Increased height to 10mm for better visibility
            .faces(">Z")
            .fillet(1)  # Add fillet to top edges
        )
    
        # Cut out two smaller overlapping circles
        result = (
            result.faces(">Z")
            .workplane()
            .circle(5)  # First hole with radius 5mm
            .circle(5, (15, 0))  # Second hole offset by 15mm in X
            .cutThruAll()  # Cut through entire object
            .faces("<Z")
            .fillet(1)  # Add fillet to bottom edges
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00996457/gpt_generated.stl')
