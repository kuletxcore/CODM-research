#!/usr/bin/env python3
"""Count A-1.1 local CODPostEffectChain script references, without exporting assets.

Requires UnityPy; input is the extracted assets/bin/Data directory. This is a
component-reference census, not a search of native code or asset packs.
"""
import argparse
import collections
import struct


def script_pointer(data):
    # Unity 5.6 MonoBehaviour: GameObject PPtr (12), enabled + padding (4),
    # then script PPtr (int32 file ID, int64 path ID).
    if len(data) < 28:
        raise ValueError("short MonoBehaviour header")
    return struct.unpack_from("<iq", data, 16)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", nargs="?")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        assert script_pointer(bytes(16) + struct.pack("<iq", 1, 24168)) == (1, 24168)
        try:
            script_pointer(bytes(27))
        except ValueError:
            pass
        else:
            raise AssertionError("truncated header accepted")
        print("header selftest passed")
        return
    if not args.data_dir:
        parser.error("supply an extracted assets/bin/Data directory")
    import UnityPy

    env = UnityPy.load(args.data_dir)
    scripts = []
    behaviours = []
    errors = collections.Counter()
    for obj in env.objects:
        if obj.type.name == "MonoScript":
            try:
                script = obj.read()
                if script.m_ClassName == "CODPostEffectChain" and script.m_Namespace == "":
                    scripts.append((obj.assets_file.name, obj.path_id))
            except Exception as exc:
                errors["MonoScript " + type(exc).__name__] += 1
        elif obj.type.name == "MonoBehaviour":
            behaviours.append(obj)
    if len(scripts) != 1 or errors:
        raise SystemExit(f"Expected one readable target script and no errors: {scripts}, {errors}")

    target_file, target_id = scripts[0]
    refs = collections.Counter()
    hits = []
    control_count = 0
    for obj in behaviours:
        try:
            file_id, path_id = script_pointer(obj.get_raw_data())
            if file_id == 0:
                dest = obj.assets_file.name
            elif 0 < file_id <= len(obj.assets_file.externals):
                dest = obj.assets_file.externals[file_id - 1].path
            else:
                raise ValueError("invalid external file ID")
            refs[dest] += 1
            if (dest, path_id) == (target_file, target_id):
                hits.append((obj.assets_file.name, obj.path_id))
            # The normal reader can decode some complete behaviours. Check the
            # two independent interpretations of their header whenever it can.
            try:
                pointer = obj.read().m_Script
            except Exception:
                pass
            else:
                if (pointer.m_FileID, pointer.m_PathID) != (file_id, path_id):
                    raise ValueError("header disagrees with UnityPy reader")
                control_count += 1
        except Exception as exc:
            errors["MonoBehaviour " + type(exc).__name__] += 1
    print(f"target script: {target_file}, path ID {target_id}")
    print(f"MonoBehaviours: {len(behaviours)}, target references: {len(hits)}")
    print(f"references to target script file: {refs[target_file]}")
    print(f"headers cross-checked with full reader: {control_count}")
    print(f"header/reader errors: {dict(errors)}")
    for filename, path_id in hits:
        print(f"target component: {filename}, path ID {path_id}")
    if errors or not control_count:
        raise SystemExit("incomplete or unverified census")


if __name__ == "__main__":
    main()
