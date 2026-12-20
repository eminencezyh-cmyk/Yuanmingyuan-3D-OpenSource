"""Retain provenance of appended data using relative paths. These records are not linked libraries."""
from pathlib import Path
from collections import Counter
import bpy,os
def records():
    return [ob.library_weak_reference for ob in bpy.data.all_ids if ob.library_weak_reference and not ob.library]
def check():
    paths=Counter(p for p in bpy.utils.blend_paths(absolute=False,packed=False,local=True) if p)
    weak=Counter(x.filepath for x in records())
    assert not bpy.data.libraries and paths==weak,(paths-weak,weak-paths)
    return weak
def normalize(target,external):
    # Some Blender versions keep an empty Library ID until the first save.
    # Check that every appended data-block is local before removing the unused ID.
    for lib in list(bpy.data.libraries):
        assert Path(bpy.path.abspath(lib.filepath)).resolve() == external.resolve()
        assert not any(item.library == lib for item in bpy.data.all_ids)
        bpy.data.libraries.remove(lib)
    check()
    dst='//'+os.path.relpath(external,target.parent)
    refs=records()
    for a in refs:
        assert Path(bpy.path.abspath(a.filepath)).resolve()==external.resolve(),a.filepath
        a.filepath=dst
    weak=check()
    assert weak==Counter({dst:len(refs)})
    return dict(count=len(refs),relative=dst,linked_libraries=0)
