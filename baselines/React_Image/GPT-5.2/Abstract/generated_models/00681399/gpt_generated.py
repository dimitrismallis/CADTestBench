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
        # --- Parameters (mm) ---
        block_size = 40.0      # square side length
        block_h = 20.0         # block thickness/height
    
        hole_d = 14.0          # diameter of hole in block
        pipe_wall = 2.0        # radial wall thickness of pipe
        pipe_h = block_h * 0.9 # "almost the same amount as the square"
    
        # Derived
        hole_r = hole_d / 2.0
        pipe_outer_r = hole_r + pipe_wall
    
        # --- Model ---
        # 1) Square block
        base = cq.Workplane("XY").rect(block_size, block_size).extrude(block_h)
    
        # 2) Hole from top face using negative extrusion (downward cut)
        base = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(hole_r)
            .cutBlind(-block_h)   # negative = cut downward into the block
        )
    
        # 3) Annulus (ring) on the top face with inner dia matching the hole
        #    Then extrude upward to form a hollow pipe.
        pipe = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(pipe_outer_r)
            .circle(hole_r)          # inner circle, same as hole
            .extrude(pipe_h)         # fuse by default
        )
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681399/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681399/gpt_generated.step')
