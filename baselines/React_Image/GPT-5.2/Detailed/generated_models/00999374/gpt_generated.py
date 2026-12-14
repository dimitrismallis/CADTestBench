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
        # --- Sketch points (as given) ---
        pts = [
            (-0.215997, -0.071707),
            (0.283196/2 - 0.086266, -0.571139/2 + 0.128415),
            (0.283196/2 + 0.154673, 0.571139/2 - 0.103869),
            (0.283196/3 - 0.094331, 0.571139 - 0.45031),
        ]
        body_h = 0.493701
    
        # Prism dims
        prism_x = 0.1323
        prism_y = 0.78659
        prism_z = 0.203642
    
        rot_z_deg = -41.7
        target_center = cq.Vector(0.223543, -0.361526, 0.301748)
    
        # --- Main body ---
        body = cq.Workplane("XY").polyline(pts).close().extrude(body_h)
    
        # Choose a side face "edge extrusion" to attach to: max +X face
        side_face_center = body.faces(">X").val().Center()
    
        # We'll attach prism center to the *given* target position, but also ensure it's
        # plausibly attached by moving the body so that the chosen face center coincides
        # with the target point in XY (Z left unchanged).
        # This keeps the prism attached and respects the absolute prism placement.
        body_shift = cq.Vector(
            target_center.x - side_face_center.x,
            target_center.y - side_face_center.y,
            0.0
        )
        body = body.translate(body_shift)
    
        # Recompute side face center after moving body (for robust attachment)
        side_face_center = body.faces(">X").val().Center()
    
        # --- Prism: build centered at origin, rotate about its own center, then place ---
        prism = cq.Workplane("XY").box(prism_x, prism_y, prism_z, centered=True)
        prism = prism.rotate((0, 0, 0), (0, 0, 1), rot_z_deg)
    
        # Place prism so its center is at the target point (as specified)
        prism = prism.translate(target_center.toTuple())
    
        # Union (now they should overlap/attach near the selected side face center)
        result = body.union(prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00999374/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00999374/gpt_generated.step')
