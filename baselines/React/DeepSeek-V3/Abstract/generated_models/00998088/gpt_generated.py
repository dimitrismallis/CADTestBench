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
        # Create main rectangular plate
        plate = cq.Workplane("XY").rect(100, 30).extrude(5)
    
        # Create first square cutout with rounded corners
        square1 = (
            plate.faces(">Z").workplane()
            .transformed(offset=(-40, 0, 0))
            .rect(10, 10)
            .extrude(5)  # Extrude through entire plate thickness
            .edges("|Z and >X and >Y").fillet(2)
            .edges("|Z and <X and >Y").fillet(2)
        )
    
        # Create second square cutout with rounded corners
        square2 = (
            plate.faces(">Z").workplane()
            .transformed(offset=(40, 0, 0))
            .rect(10, 10)
            .extrude(5)  # Extrude through entire plate thickness
            .edges("|Z and >X and >Y").fillet(2)
            .edges("|Z and <X and >Y").fillet(2)
        )
    
        # Cut the squares from the main plate
        plate = plate.cut(square1).cut(square2)
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, '/home/make/GIT_CODE/cad-experiments-runner/experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00998088/gpt_generated.stl')
