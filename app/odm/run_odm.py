import argparse
from app.odm.odm_logic import run_odm_for_scene

def main():
    ap = argparse.ArgumentParser(description="Run ODM for a scene in datasets/<scene>/images")
    ap.add_argument("--scene", required=True, help="Scene name (folder under datasets/)")
    ap.add_argument("--no-batch", action="store_true",
                    help="Do not use app/tools/run_odm.bat even on Windows; use docker directly.")
    ap.add_argument("--arg", action="append", default=[],
                    help="Extra args passed to ODM (repeatable).")
    args = ap.parse_args()

    run_odm_for_scene(
        scene_name=args.scene,
        use_batch=not args.no_batch,
        extra_args=args.arg
    )
    print(f"✅ ODM finished for scene: {args.scene}")

if __name__ == "__main__":
    main()



#  in repo root (PRJ380)
# python -m app.odm.run_odm --scene Accident_A01
