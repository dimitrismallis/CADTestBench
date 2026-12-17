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
        # Create cylinder with height twice diameter
        diameter = 20
        height = 2 * diameter
        cylinder = cq.Workplane("XY").circle(diameter/2).extrude(height)
    
        # Create precise angled cutting plane
        # Positioned to remove exactly 1/3 of the volume
        cutting_tool = (
            cq.Workplane("XZ")
            .rect(diameter*3, height*3)
            .extrude(diameter*3)
            .rotate((0,0,0), (1,0,0), 45)
            .translate((0, -diameter/3, 0))
        )
    
        # Perform the cut
        sliced = cylinder.cut(cutting_tool)
    
        # Add fillets only to the circular edges
        sliced = sliced.edges("%CIRCLE").fillet(1)
    
        return sliced
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
