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
        # Dimensions (using given "units" directly as CadQuery units)
        base_len = 0.9375
        base_wid = 1.5
        base_h   = 0.375
    
        # L-shape parameters
        short_arm_len = 0.234375
        arm_thk_y     = 0.328125   # thickness of the arms in Y direction
        l_extrude_h   = 0.328125   # height of the L-shaped block above the base
    
        # Base block (centered about origin by default)
        result = cq.Workplane("XY").box(base_len, base_wid, base_h, centered=True)
    
        # Create an L-shaped 2D sketch anchored to the +X,+Y corner of the base top face.
        # We'll form it as the union of two rectangles in a Sketch (additive).
        #
        # Use workplane on the top face and placeSketch, then extrude.
        # Coordinates in sketch are relative to the workplane origin at the face center.
        x_max = base_len / 2.0
        y_max = base_wid / 2.0
    
        # Long arm: full length in X, thickness arm_thk_y along +Y edge
        long_arm_cx = 0.0
        long_arm_cy = y_max - arm_thk_y / 2.0
    
        # Short arm: short_arm_len in X along +X edge, full width in Y
        short_arm_cx = x_max - short_arm_len / 2.0
        short_arm_cy = 0.0
    
        l_sk = (
            cq.Sketch()
            .push([(long_arm_cx, long_arm_cy)])
            .rect(base_len, arm_thk_y, mode="a")
            .push([(short_arm_cx, short_arm_cy)])
            .rect(short_arm_len, base_wid, mode="a")
        )
    
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .placeSketch(l_sk)
            .extrude(l_extrude_h, combine=True)
        )
    
        # Translate entire structure vertically by half the height of the base block
        # (moves bottom of base up to Z=0)
        result = result.translate((0, 0, base_h / 2.0))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998012/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998012/gpt_generated.step')
