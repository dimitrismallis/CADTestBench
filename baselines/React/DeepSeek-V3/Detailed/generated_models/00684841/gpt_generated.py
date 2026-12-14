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
        # Create the first sector (90 degree arc) on XZ plane
        sector1 = (
            cq.Workplane("XZ")
            .moveTo(0.18, 0)
            .threePointArc((0.18 * math.cos(math.pi/4), 0.18 * math.sin(math.pi/4)), 
                          (0, 0.18))
            .close()
        )
    
        # Create rectangular path on XY plane
        path = (
            cq.Workplane("XY")
            .rect(0.0075, 0.750037)
            .edges()
            .val()
        )
    
        # Create base solid by sweeping sector along path
        base = (
            cq.Workplane("XY")
            .newObject([sector1.sweep(path, makeSolid=True)])
            .findSolid()
        )
    
        # Create second slightly smaller sector for cutting
        sector2 = (
            cq.Workplane("XZ")
            .moveTo(0.18, 0)
            .threePointArc((0.18 * math.cos(math.pi/4), 0.18 * math.sin(math.pi/4)), 
                          (0, 0.18))
            .close()
        )
    
        # Create cutting solid
        cutter = (
            cq.Workplane("XY")
            .newObject([sector2.sweep(path, makeSolid=True)])
            .findSolid()
        )
    
        # Perform the cut operation
        final = base.cut(cutter)
    
        # Create workplane with the final solid
        result = cq.Workplane("XY").newObject([final])
    
        # Position and rotate the final object
        result = result.translate((0.180047, -0.375015, 0))
        result = result.rotate((0, 0, 0), (0, 0, 1), 180)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00684841/gpt_generated.stl')
