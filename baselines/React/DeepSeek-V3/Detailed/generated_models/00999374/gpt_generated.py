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
        # Create the irregular rhombus main body with fillets
        points = [
            (-0.215997, -0.071707),
            (0.283196/2 - 0.086266, -0.571139/2 + 0.128415),
            (0.283196/2 + 0.154673, 0.571139/2 - 0.103869),
            (0.283196/3 - 0.094331, 0.571139 - 0.45031)
        ]
    
        main_body = (
            cq.Workplane("XY")
            .polyline(points)
            .close()
            .extrude(0.493701)
            .edges("|Z").fillet(0.02)  # Fillet vertical edges
        )
    
        # Create shovel arm with improved connection
        shovel_arm = (
            cq.Workplane("XY")
            .box(0.1323, 0.78659, 0.203642)
            .edges("|Z").fillet(0.01)  # Fillet edges
            .rotate((0, 0, 0), (0, 0, 1), -41.7)
            .translate((0.223543, -0.361526, 0.301748))
        )
    
        # Add pivot joint cylinder
        pivot = (
            cq.Workplane("XY")
            .workplane(offset=0.2)
            .transformed(offset=(0.223543, -0.361526, 0))
            .circle(0.05)
            .extrude(0.1)
        )
    
        # Combine all parts
        final_result = main_body.union(shovel_arm).union(pivot)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00999374/gpt_generated.stl')
