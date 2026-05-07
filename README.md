# flatten-folders

A small Python script that, for every subfolder in the script's directory,
recursively moves all files up into the script's directory and then deletes
any subfolders that become empty.

## Usage

Drop `flatten_folders.py` into the folder you want to flatten, then:

```bash
python flatten_folders.py            # do it for real
python flatten_folders.py --dry-run  # preview only, no changes
```

## Behavior

- Recurses into nested subfolders &mdash; files at any depth are moved up.
- If a destination filename already exists in the script's directory, the
  moved file is renamed with a numeric suffix, e.g. `image (1).png`.
- After moving files, every subfolder that is empty is deleted (deepest
  first). The script itself and the script's own directory are never
  touched.

## Requirements

- Python 3.9+ (uses standard library only: `argparse`, `pathlib`, `shutil`).
