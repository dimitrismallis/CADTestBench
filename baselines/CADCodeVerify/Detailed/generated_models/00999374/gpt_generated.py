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
        # --- Parameters ---
        # Points for the irregular rhombus
        p0 = (-0.215997, -0.071707)
        p1 = (0.283196/2 - 0.086266, -0.571139/2 + 0.128415)
        p2 = (0.283196/2 + 0.154673, 0.571139/2 - 0.103869)
        p3 = (0.283196/3 - 0.094331, 0.571139 - 0.45031)
        rhombus_pts = [p0, p1, p2, p3, p0]  # Close the wire
    
        # Extrude height
        body_height = 0.493701
    
        # Rectangular prism parameters
        prism_size = (0.1323, 0.78659, 0.203642)
        prism_angle_deg = -41.7
        prism_pos = (0.223543, -0.361526, 0.301748)
    
        # --- Main body (extruded rhombus) ---
        body = (
            cq.Workplane("XY")
            .moveTo(*rhombus_pts[0])
            .lineTo(*rhombus_pts[1])
            .lineTo(*rhombus_pts[2])
            .lineTo(*rhombus_pts[3])
            .close()
            .extrude(body_height)
        )
    
        # --- Rectangular prism ---
        # Create centered at origin, then rotate and translate
        prism = (
            cq.Workplane("XY")
            .box(*prism_size, centered=True)
            .rotate((0,0,0), (0,0,1), prism_angle_deg)
            .translate(prism_pos)
        )
    
        # --- Combine (union) ---
        result = body.union(prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00999374/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00999374/gpt_generated.step')
