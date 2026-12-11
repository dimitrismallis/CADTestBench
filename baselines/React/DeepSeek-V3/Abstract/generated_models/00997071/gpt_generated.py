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
        # Main dimensions
        main_width = 40
        main_height = 30
        tab_radius = 6
        thickness = 6
        hole_radius = 4
    
        # Create puzzle piece
        result = (
            cq.Workplane("XY")
            # Main rectangle with male tab
            .rect(main_width, main_height)
            .pushPoints([(-main_width/2, 0)])
            .circle(tab_radius)
            .extrude(thickness)
            # Add female tab (cutout)
            .faces(">Z")
            .workplane()
            .pushPoints([(main_width/2, 0)])
            .circle(tab_radius)
            .cutThruAll()
            # Add fillets to smooth edges
            .edges("|Z").fillet(1.5)
            .edges(">Z or <Z").fillet(0.5)
            # Center hole
            .faces(">Z")
            .workplane()
            .hole(2 * hole_radius)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997071/gpt_generated.stl')
