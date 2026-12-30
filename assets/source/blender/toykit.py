"""Boîte à outils des modèles « jouet » : des formes simples, une couleur par face, un .glb léger.

Repère Blender : X = largeur, Z = hauteur, -Y = vers le joueur (la vue de face de Blender est
donc ce que voit le joueur). 1 unité = 1 mètre = 1 couloir.
"""

import math

import bpy  # en premier : c'est lui qui fournit bmesh et mathutils

import bmesh
from mathutils import Euler, Matrix, Vector
from mathutils.geometry import tessellate_polygon

# Couleurs utilisées, dans l'ordre d'apparition. Une face retient son indice dans cette liste
# (material_index), converti en couleur de sommet à l'export : pas de texture, un seul matériau.
_colors = []


def _index(color):
    if color not in _colors:
        _colors.append(color)
    return _colors.index(color)


def shade(color, factor):
    """Éclaircit (> 1) ou assombrit (< 1) une couleur 0xRRGGBB."""
    channels = [(color >> s) & 255 for s in (16, 8, 0)]
    r, g, b = (max(0, min(255, round(c * factor))) for c in channels)
    return (r << 16) | (g << 8) | b


class Part:
    """Une pièce du modèle : un nœud du .glb, avec son pivot (utile pour les jambes, les roues)."""

    def __init__(self, name, pivot=(0, 0, 0)):
        self.name = name
        self.pivot = Vector(pivot)
        self.bm = bmesh.new()

    def _add(self, tmp, color, at, rot, bevel=0, scale=None, closed=True):
        if bevel:
            bmesh.ops.bevel(
                tmp, geom=tmp.edges[:], offset=bevel, segments=1, profile=0.5, affect="EDGES"
            )
        matrix = Matrix.Translation(at) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
        if scale:
            matrix = matrix @ Matrix.Diagonal((*scale, 1))
        bmesh.ops.transform(tmp, matrix=matrix, verts=tmp.verts)
        if color is not None:
            index = _index(color)
            for face in tmp.faces:
                face.material_index = index
        if closed:  # une surface ouverte garde l'orientation donnée par l'ordre de ses points
            bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
        mesh = bpy.data.meshes.new("tmp")
        tmp.to_mesh(mesh)
        tmp.free()
        self.bm.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
        return self

    def box(self, w, d, h, at, color, bevel=0, rot=(0, 0, 0), top=(1, 1)):
        """Pavé posé sur `at` (centre de sa base). `top` rétrécit le dessus : (en X, en Y)."""
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1, matrix=Matrix.Translation((0, 0, 0.5)))
        for v in tmp.verts:
            kx, ky = top if v.co.z > 0.5 else (1, 1)
            v.co = Vector((v.co.x * w * kx, v.co.y * d * ky, v.co.z * h))
        return self._add(tmp, color, at, rot, bevel)

    def cyl(self, r, h, at, color, r2=None, sides=8, rot=(0, 0, 0), bevel=0, scale=None):
        """Cylindre ou cône posé sur `at`. `r2` = rayon du dessus."""
        tmp = bmesh.new()
        bmesh.ops.create_cone(
            tmp,
            cap_ends=True,
            segments=sides,
            radius1=r,
            radius2=r if r2 is None else r2,
            depth=h,
            matrix=Matrix.Translation((0, 0, h / 2)) @ Matrix.Rotation(math.pi / sides, 4, "Z"),
        )
        return self._add(tmp, color, at, rot, bevel, scale)

    def ball(self, r, at, color, scale=None, sub=1, rot=(0, 0, 0)):
        """Boule à facettes centrée sur `at`."""
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=r)
        return self._add(tmp, color, at, rot, scale=scale)

    def lathe(self, profile, at, colors, sides=10, rot=(0, 0, 0), scale=None):
        """Forme tournée : `profile` = [(rayon, hauteur), ...], une couleur par tranche.

        Le profil part du bas et suit l'extérieur : c'est lui qui oriente les faces.
        """
        for i, ((r1, z1), (r2, z2)) in enumerate(zip(profile, profile[1:])):
            color = colors[i % len(colors)] if isinstance(colors, (list, tuple)) else colors
            tmp = bmesh.new()
            rings = []
            for r, z in ((r1, z1), (r2, z2)):
                if r < 1e-6:
                    rings.append([tmp.verts.new((0, 0, z))])
                    continue
                angles = [2 * math.pi * (k + 0.5) / sides for k in range(sides)]
                rings.append([tmp.verts.new((r * math.cos(a), r * math.sin(a), z)) for a in angles])
            low, high = rings
            for k in range(sides):
                quad = [low[k % len(low)], low[(k + 1) % len(low)]]
                quad += [high[(k + 1) % len(high)], high[k % len(high)]]
                tmp.faces.new(list(dict.fromkeys(quad)))
            self._add(tmp, color, at, rot, scale=scale, closed=False)
        return self

    def prism(self, points, depth, at, color, rot=(0, 0, 0), bevel=0, side=None):
        """Contour (x, z) extrudé vers l'arrière de `depth`. `side` : couleur de la tranche."""
        tmp = bmesh.new()
        front = [tmp.verts.new((x, 0, z)) for x, z in points]
        back = [tmp.verts.new((x, depth, z)) for x, z in points]
        faces = [tmp.faces.new(front), tmp.faces.new(back[::-1])]
        n = len(points)
        sides = [
            tmp.faces.new((front[i], front[(i + 1) % n], back[(i + 1) % n], back[i]))
            for i in range(n)
        ]
        if side is None:
            return self._add(tmp, color, at, rot, bevel)
        for face in faces:
            face.material_index = _index(color)
        for face in sides:
            face.material_index = _index(side)
        return self._add(tmp, None, at, rot, bevel)

    def slab(self, points, h, at, color, bevel=0):
        """Contour vu de dessus (x, y) monté sur une hauteur `h`."""
        return self.prism([(x, -y) for x, y in points], h, at, color, rot=(90, 0, 0), bevel=bevel)

    def tube(self, points, r, color, sides=6):
        """Tuyau le long d'une ligne brisée."""
        for a, b in zip(points, points[1:]):
            a, b = Vector(a), Vector(b)
            axis = b - a
            angles = axis.to_track_quat("Z", "Y").to_euler()
            self.cyl(r, axis.length, a, color, sides=sides, rot=[math.degrees(x) for x in angles])
        return self

    def poly(self, points, color):
        """Une seule face plate, visible du côté où ses points tournent en sens antihoraire."""
        tmp = bmesh.new()
        tmp.faces.new([tmp.verts.new(p) for p in points])
        return self._add(tmp, color, (0, 0, 0), (0, 0, 0), closed=False)

    def join(self, other):
        """Absorbe une autre pièce, qui n'aura donc pas de nœud à elle."""
        mesh = bpy.data.meshes.new("tmp")
        other.bm.to_mesh(mesh)
        other.bm.free()
        self.bm.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
        return self

    def moved(self, at, turn=0):
        """Déplace toute la pièce, tournée de `turn` degrés autour de la verticale."""
        matrix = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z")
        bmesh.ops.transform(self.bm, matrix=matrix, verts=self.bm.verts)
        return self

    def front(self, x, z, w, h, color, y=0.0):
        """Rectangle plat tourné vers la rue, centré en `x`, posé en `z` : un détail à 2 triangles."""
        x0, x1 = x - w / 2, x + w / 2
        return self.poly([(x0, y, z), (x1, y, z), (x1, y, z + h), (x0, y, z + h)], color)

    def cull(self, hidden):
        """Supprime les faces que le joueur ne voit jamais. `hidden(centre, normale, aire) -> bool`."""
        self.bm.normal_update()
        faces = [
            f for f in self.bm.faces if hidden(f.calc_center_median(), f.normal, f.calc_area())
        ]
        bmesh.ops.delete(self.bm, geom=faces, context="FACES")
        return self

    def to_object(self):
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(-self.pivot), verts=self.bm.verts)
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        layer = mesh.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
        for face in mesh.polygons:
            color = _colors[face.material_index]
            rgba = [((color >> s) & 255) / 255 for s in (16, 8, 0)] + [1]
            for loop in face.loop_indices:
                layer.data[loop].color_srgb = rgba
            face.material_index = 0
        obj = bpy.data.objects.new(self.name, mesh)
        obj.location = self.pivot
        return obj


def ground_faces(center, normal, area=0):
    """Faces posées par terre : invisibles."""
    return normal.z < -0.9 and center.z < 0.02


# ---------------------------------------------------------------------------- faces superposées

# Deux faces au même endroit clignotent dès qu'on bouge. La dernière posée avance d'un rien (m).
GAP = 0.003
# En dessous, personne ne le verra (m²).
SPECK = 2e-4


def settle(parts):
    """Écarte les faces de couleurs différentes posées exactement l'une sur l'autre, toutes pièces
    confondues : une enseigne aussi large que sa façade, un trait peint au ras d'une dalle..."""
    planes = {}
    for part in parts:
        part.bm.normal_update()
        part.bm.faces.ensure_lookup_table()
        raised = {}
        for face in part.bm.faces:
            normal = face.normal
            if normal.length < 0.5 or face.calc_area() < SPECK:
                continue
            offset = normal.dot(face.verts[0].co)
            axis = Vector((0, 0, 1)) if abs(normal.z) < 0.9 else Vector((1, 0, 0))
            u = axis.cross(normal).normalized()
            v = normal.cross(u)
            shape = [Vector((p.co.dot(u), p.co.dot(v))) for p in face.verts]
            box = (min(p.x for p in shape), max(p.x for p in shape), min(p.y for p in shape), max(p.y for p in shape))
            heading = tuple(round(c, 2) + 0.0 for c in normal)
            slot = round(offset / GAP)
            below = [
                other
                for near in (slot - 1, slot, slot + 1)
                for other in planes.get((*heading, near), ())
                if other["color"] != face.material_index
                and abs(other["offset"] - offset) < GAP / 3
                and other["box"][0] < box[1]
                and box[0] < other["box"][1]
                and other["box"][2] < box[3]
                and box[2] < other["box"][3]
                and shared_area(other["shape"], shape) > SPECK
            ]
            level = 1 + max((other["level"] for other in below), default=-1)
            if level:
                raised.setdefault(level, []).append(face)
            entry = {"color": face.material_index, "offset": offset, "box": box, "shape": shape, "level": level}
            planes.setdefault((*heading, slot), []).append(entry)
        for level, faces in raised.items():
            fresh = bmesh.ops.split(part.bm, geom=faces)["geom"]
            moves = {}
            for face in (item for item in fresh if isinstance(item, bmesh.types.BMFace)):
                heading = tuple(round(c, 2) for c in face.normal)
                for vert in face.verts:
                    moves.setdefault(vert, {})[heading] = face.normal.copy()
            for vert, normals in moves.items():
                vert.co += sum(normals.values(), Vector()) * GAP * level


def shared_area(a, b):
    """Surface commune à deux contours du même plan (m²)."""
    return sum(clipped(s, t) for s in triangles(a) for t in triangles(b))


def triangles(shape):
    flat = [Vector((p.x, p.y, 0)) for p in shape]
    corners = [(0, 1, 2)] if len(shape) == 3 else tessellate_polygon([flat])
    for i, j, k in corners:
        a, b, c = shape[i], shape[j], shape[k]
        yield (a, b, c) if (b - a).cross(c - a) > 0 else (a, c, b)


def clipped(subject, window):
    """Aire de l'intersection de deux triangles, tournés dans le même sens."""
    shape = list(subject)
    for p, q in zip(window, (*window[1:], window[0])):
        edge, kept = q - p, []
        for a, b in zip(shape, (*shape[1:], *shape[:1])):
            da, db = edge.cross(a - p), edge.cross(b - p)
            if da >= 0:
                kept.append(a)
            if (da > 0 > db) or (da < 0 < db):
                kept.append(a + (b - a) * (da / (da - db)))
        shape = kept
        if len(shape) < 3:
            return 0
    return abs(sum(a.cross(b) for a, b in zip(shape, (*shape[1:], shape[0])))) / 2


def export(path, variants):
    """Écrit un .glb. `variants` = liste de listes de `Part` : le jeu en choisit une par objet.

    Blender impose des noms uniques : les pièces de la variante 2 s'appellent `leg_l-2`, etc.
    """
    bpy.ops.wm.read_factory_settings(use_empty=True)
    link = bpy.context.scene.collection.objects.link
    for i, parts in enumerate(variants):
        root = bpy.data.objects.new(f"variant_{i + 1}", None)
        link(root)
        settle(parts)
        for part in parts:
            if i:
                part.name += f"-{i + 1}"
            obj = part.to_object()
            obj.parent = root
            link(obj)
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        export_materials="NONE",
        export_vertex_color="ACTIVE",
        export_normals=False,
        export_texcoords=False,
        export_animations=False,
        export_yup=True,
    )
