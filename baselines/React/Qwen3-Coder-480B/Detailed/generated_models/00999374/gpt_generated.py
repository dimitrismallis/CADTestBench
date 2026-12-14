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
        # Calculate rhombus points
        p1 = (-0.215997, -0.071707)
        p2 = (0.283196/2 - 0.086266, -0.571139/2 + 0.128415)
        p3 = (0.283196/2 + 0.154673, 0.571139/2 - 0.103869)
        p4 = (0.283196/3 - 0.094331, 0.571139 - 0.45031)
    
        # Create the rhombus sketch
        rhombus_wire = (
            cq.Workplane("XY")
            .moveTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .lineTo(p4[0], p4[1])
            .close()
        )
    
        # Extrude the rhombus to form the main body
        extrusion_height = 0.493701
        main_body = rhombus_wire.extrude(extrusion_height)
    
        # Create rectangular prism
        prism = (
            cq.Workplane("XY")
            .box(0.1323, 0.78659, 0.203642, centered=True)
        )
    
        # Rotate the prism by -41.7 degrees around Z-axis
        prism = prism.rotate((0, 0, 0), (0, 0, 1), -41.7)
    
        # Translate the prism to the specified position
        prism = prism.translate((0.223543, -0.361526, 0.301748))
    
        # Union the prism with the main body
        result = main_body.union(prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00999374/gpt_generated.stl')
