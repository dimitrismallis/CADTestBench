==============================================================================
CADQUERY QUERY / INSPECTION REFERENCE (USE THIS, DO NOT INVENT APIS)
==============================================================================
You must only use the following CadQuery querying/inspection APIs and selector syntax.

------------------------------------------------------------------------------
A) Core selector methods (query geometry from a Workplane)
------------------------------------------------------------------------------
Use these to select geometry subsets from `final_result`:

- final_result.faces(selector=None)
- final_result.edges(selector=None)
- final_result.vertices(selector=None)
- final_result.solids(selector=None)
- final_result.shells(selector=None)

Useful stack helpers in the Workplane API object:
- final_result.size()  -> number of items currently on the Workplane stack
- final_result.val()   -> single selected object (expects exactly one)
- final_result.vals()  -> list of selected objects 
- final_result.solids() -> list of solids (if any) in the current selection
- these methods can be used to get the shape(s) for further inspection, the methods above are not present on Shape objects.

Selection size/count:
- .faces(), .edges(), .vertices(), .solids(), .shells() all return a Workplane object, so to get the count of selected items use:
- final_result.faces(...).size(), final_result.edges(...).size(), final_result.solids().size() etc.

------------------------------------------------------------------------------
B) Selector string modifiers (how to filter)
------------------------------------------------------------------------------
Axis strings: X, Y, Z, and combined axes: XY, XZ, YZ.

Modifiers:
- |  Parallel to axis/plane direction (ParallelDirSelector)
- #  Perpendicular to axis/plane direction (PerpendicularDirSelector)
- +  Positive direction (DirectionSelector)
- -  Negative direction (DirectionSelector)
- >  Maximum in a direction (DirectionMinMaxSelector with directionMax=True)
- <  Minimum in a direction (DirectionMinMaxSelector with directionMax=False)
- %  Type selector (TypeSelector)

Examples:
- faces(">Z")      -> top face (max Z)
- faces("<Z")      -> bottom face (min Z)
- faces("|Z")      -> faces parallel to XY plane
- faces("#Z")      -> faces perpendicular to Z
- edges("|Z")      -> edges parallel to Z
- faces("%Plane")  -> planar faces
- faces("%Cylinder") -> cylindrical faces (holes/shafts)
- edges("%Circle") -> circular edges

------------------------------------------------------------------------------
C) Named planes and global directions
------------------------------------------------------------------------------
All direction selectors refer to global axes (not local feature axes).

Assume:
- XY is the base plane
- Z is the vertical axis

(Prefer selectors like >Z, <Z, |Z, #Z instead of named plane strings.)

------------------------------------------------------------------------------
D) Common filtering patterns
------------------------------------------------------------------------------
Faces:
- faces("+Z") / faces("-Z")  -> faces with normals aligned +Z / -Z
- faces(">Z") / faces("<Z")  -> face(s) at max/min Z location
- faces("%Plane")            -> planar faces
- faces("%Cylinder")         -> cylindrical faces

Edges:
- edges("|Z")                -> edges parallel to Z
- edges("%Circle")           -> circular edges

Vertices:
- vertices(">Y")             -> vertex farthest in +Y
- vertices("<X")             -> vertex farthest in -X

------------------------------------------------------------------------------
E) Geometry inspection APIs (operate on selected shapes)
------------------------------------------------------------------------------
Workplane / solid: Represents a coordinate system + a stack of geometry (e.g. Shape objects).
- obj = final_result.val()
- bbox = obj.BoundingBox()
  - bbox.xmin, bbox.xmax, bbox.ymin, bbox.ymax, bbox.zmin, bbox.zmax
  - bbox.xlen, bbox.ylen, bbox.zlen
- obj.Volume()
- obj.Center()

Shape: Base class for all geometric objects. (e.g., Face, Edge, Solid, Wire, Vertex, Shell)
- shape = final_result.val()

- shape.CenterOfBoundBox(tolerance: float | None = None) → Vector   # return Center of the bounding box of this shape
  Used for centering and symmetry assertions.
 
- shape.Area() -> float # return The surface area of all faces in this Shape
  Useful for face-related requirements.
 
- shape.Volume(tol: float | None = None)→ float # return The volume of this Shape
  Useful for solids, confirms material amount and indirectly confirms holes and cutouts.

- shape.isInside(point: Vector | Tuple[int | float, int | float] | Tuple[int | float, int | float, int | float], tolerance: float = 1e-06)→ bool # return True if the given point is inside this Shape
  Useful for containment or intersection assertions.

- shape.facesIntersectedByLine(point: Vector | Tuple[int | float, int | float] | Tuple[int | float, int | float, int | float], axis: Vector | Tuple[int | float, int | float] | Tuple[int | float, int | float, int | float], tol: float = 0.0001, direction: Literal['AlongAxis', 'Opposite'] | None = None) → List[Face] # return List of faces intersected by a line defined by a point and an axis
  Useful for checking holes or cutouts along a direction.

- static centerOfMass(obj: Shape)→ Vector # return Center of mass of the given Shape (cq.Shape.centerOfMass(shape))
  Useful for centering and symmetry assertions.
