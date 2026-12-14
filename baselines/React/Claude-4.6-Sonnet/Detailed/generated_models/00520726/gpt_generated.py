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
        # Dimensions
        block_l = 0.5
        block_w = 0.5
        block_h = 0.633333
    
        cyl_h = 0.116667
        cyl_d = 0.316667
        cyl_r = cyl_d / 2
    
        cav_l = 0.411666
        cav_w = 0.411666
        cav_depth = 0.533333
        cav_recess = 0.05  # bottom of cavity is 0.05 above block bottom
    
        # Create the rectangular block centered at origin
        # Block goes from Z = -block_h/2 to Z = +block_h/2
        block = cq.Workplane("XY").box(block_l, block_w, block_h)
    
        # Add cylinder on top of the block
        # Top of block is at Z = block_h/2
        # Cylinder sits on top, so its base is at Z = block_h/2
        # Cylinder center is at Z = block_h/2 + cyl_h/2
        result = (
            block
            .faces(">Z")
            .workplane()
            .circle(cyl_r)
            .extrude(cyl_h)
        )
    
        # Cut cavity from the bottom
        # Block bottom is at Z = -block_h/2
        # Cavity is recessed 0.05 from bottom, so cavity bottom (floor) is at Z = -block_h/2 + cav_recess
        # Cavity has depth 0.533333, so cavity top is at Z = -block_h/2 + cav_recess + cav_depth
        # The cavity is open at the bottom of the block
        # We create a box for the cavity: height = cav_depth, positioned so its bottom is at cav_recess from block bottom
    
        # Cavity box center Z (relative to block center):
        # Block bottom at -block_h/2
        # Cavity floor at -block_h/2 + cav_recess
        # Cavity top at -block_h/2 + cav_recess + cav_depth
        # Cavity center Z = -block_h/2 + cav_recess + cav_depth/2
    
        cav_center_z = -block_h/2 + cav_recess + cav_depth/2
    
        # Create cavity cutter
        cavity_cutter = (
            cq.Workplane("XY")
            .box(cav_l, cav_w, cav_depth, centered=(True, True, True))
            .translate((0, 0, cav_center_z))
        )
    
        result = result.cut(cavity_cutter)
    
        # Now translate so the base of the rectangle aligns with Z=0
        # Currently block bottom is at Z = -block_h/2
        # We need to move up by block_h/2
        result = result.translate((0, 0, block_h/2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00520726/gpt_generated.stl')
