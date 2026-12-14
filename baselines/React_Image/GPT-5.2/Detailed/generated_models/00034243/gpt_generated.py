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
        # --- Parameters (units as given) ---
        main_d = 1.5
        main_r = main_d / 2.0
        height = 0.1
    
        hole_d = 0.1124
        hole_r = hole_d / 2.0
    
        padding = 0.041187
    
        # Offset from center per prompt:
        # half main radius - half hole diameter - padding
        offset = (main_r / 2.0) - hole_r - padding
    
        # --- Base solid ---
        part = cq.Workplane("XY").circle(main_r).extrude(height)
    
        # --- Hole pattern: square, rotated 45 degrees ---
        base_pts = [( offset,  offset),
                    ( offset, -offset),
                    (-offset,  offset),
                    (-offset, -offset)]
    
        ang = math.radians(45.0)
        ca, sa = math.cos(ang), math.sin(ang)
    
        rot_pts = [(
            x * ca - y * sa,
            x * sa + y * ca
        ) for (x, y) in base_pts]
    
        part = (
            part.faces(">Z")
                .workplane(centerOption="CenterOfMass")
                .pushPoints(rot_pts)
                .hole(hole_d)  # through hole by default when depth=None
        )
    
        # --- Global transforms ---
        # Rotate the whole part 90 degrees around Y-axis
        part = part.rotate((0, 0, 0), (0, 1, 0), 90)
    
        # Translate so bounding box center is at origin
        bb = part.val().BoundingBox()
        cx = (bb.xmin + bb.xmax) / 2.0
        cy = (bb.ymin + bb.ymax) / 2.0
        cz = (bb.zmin + bb.zmax) / 2.0
        part = part.translate((-cx, -cy, -cz))
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00034243/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00034243/gpt_generated.step')
